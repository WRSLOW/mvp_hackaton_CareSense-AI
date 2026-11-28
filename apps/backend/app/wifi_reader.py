import hashlib
import re
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, datetime

from app.schemas import TelemetryIn


@dataclass(frozen=True)
class NetshReading:
    """Parsed WiFi interface reading without exposing raw SSID/BSSID/MAC."""

    connected: bool
    interface: str
    rssi_dbm: float | None
    estimated_rssi_dbm: float | None
    signal_quality_percent: int | None
    radio_link_id: str
    error_reason: str | None = None


def estimate_rssi_from_quality(quality_percent: int) -> float:
    """Standard Windows signal quality (%) to approximate dBm mapping."""
    clamped = max(0, min(100, quality_percent))
    return round((clamped / 2.0) - 100.0, 1)


def _hash_link_id(ssid: str, bssid: str, band: str, channel: str) -> str:
    raw = f"{ssid}|{bssid}|{band}|{channel}".encode()
    digest = hashlib.sha256(raw).hexdigest()[:8]
    band_tag = band.lower().replace(" ", "") if band else "wifi"
    ch_tag = f"ch{channel}" if channel else "ch0"
    return f"link-{band_tag}-{ch_tag}-{digest}"


def _extract_field(block: str, pattern: str) -> str | None:
    match = re.search(pattern, block, re.MULTILINE | re.IGNORECASE)
    return match.group(1).strip() if match else None


def parse_netsh_interfaces(output: str, preferred_interface: str | None = None) -> NetshReading:
    """Parse `netsh wlan show interfaces` output into a privacy-safe NetshReading."""
    if not output or not output.strip():
        return NetshReading(
            connected=False,
            interface="Wi-Fi",
            rssi_dbm=None,
            estimated_rssi_dbm=None,
            signal_quality_percent=None,
            radio_link_id="disconnected",
            error_reason="Empty netsh output",
        )

    blocks = re.split(r"(?=^\s*Name\s*:)", output, flags=re.MULTILINE)
    iface_blocks = [b for b in blocks if re.search(r"^\s*Name\s*:", b, re.MULTILINE)]
    if not iface_blocks:
        return NetshReading(
            connected=False,
            interface="Wi-Fi",
            rssi_dbm=None,
            estimated_rssi_dbm=None,
            signal_quality_percent=None,
            radio_link_id="no-interface",
            error_reason="No WiFi interface found in netsh output",
        )

    selected = iface_blocks[0]
    if preferred_interface:
        for blk in iface_blocks:
            name = _extract_field(blk, r"^\s*Name\s*:\s*(.+)$")
            if name and name.lower() == preferred_interface.lower():
                selected = blk
                break
    else:
        for blk in iface_blocks:
            state = _extract_field(blk, r"^\s*State\s*:\s*(\S+)")
            if state and state.lower() == "connected":
                selected = blk
                break

    iface_name = _extract_field(selected, r"^\s*Name\s*:\s*(.+)$") or "Wi-Fi"
    state = (_extract_field(selected, r"^\s*State\s*:\s*(\S+)") or "disconnected").lower()

    if state != "connected":
        return NetshReading(
            connected=False,
            interface=iface_name,
            rssi_dbm=None,
            estimated_rssi_dbm=None,
            signal_quality_percent=None,
            radio_link_id="disconnected",
            error_reason=f"Interface state is {state}",
        )

    sig_str = _extract_field(selected, r"^\s*Signal\s*:\s*(\d+)\s*%")
    rssi_str = _extract_field(selected, r"^\s*Rssi\s*:\s*(-?\d+)")
    ssid = _extract_field(selected, r"^\s*SSID\s*:\s*(.+)$") or ""
    bssid = _extract_field(selected, r"^\s*(?:AP\s+)?BSSID\s*:\s*(.+)$") or ""
    band = _extract_field(selected, r"^\s*Band\s*:\s*(.+)$") or ""
    channel = _extract_field(selected, r"^\s*Channel\s*:\s*(\d+)") or ""

    quality = int(sig_str) if sig_str is not None else None
    direct_rssi = float(rssi_str) if rssi_str is not None else None
    estimated_rssi = (
        estimate_rssi_from_quality(quality)
        if direct_rssi is None and quality is not None
        else None
    )

    if direct_rssi is None and estimated_rssi is None:
        return NetshReading(
            connected=True,
            interface=iface_name,
            rssi_dbm=None,
            estimated_rssi_dbm=None,
            signal_quality_percent=quality,
            radio_link_id=_hash_link_id(ssid, bssid, band, channel),
            error_reason="Connected but neither Rssi nor Signal quality exposed",
        )

    return NetshReading(
        connected=True,
        interface=iface_name,
        rssi_dbm=direct_rssi,
        estimated_rssi_dbm=estimated_rssi,
        signal_quality_percent=quality,
        radio_link_id=_hash_link_id(ssid, bssid, band, channel),
    )


class LaptopWiFiCollector:
    """Non-blocking Windows netsh WLAN poller."""

    def __init__(
        self,
        device_id: str = "laptop-wifi-001",
        preferred_interface: str | None = None,
        timeout_sec: float = 2.0,
    ) -> None:
        self.device_id = device_id
        self.preferred_interface = preferred_interface
        self.timeout_sec = timeout_sec
        self._seq = 0

    def poll_once(self) -> TelemetryIn:
        """Execute a single bounded netsh poll and return a TelemetryIn sample."""
        self._seq += 1
        now = datetime.now(UTC)
        try:
            proc = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True,
                text=True,
                timeout=self.timeout_sec,
                check=False,
            )
            if proc.returncode != 0:
                return TelemetryIn(
                    device_id=self.device_id,
                    timestamp=now,
                    source="LAPTOP_LIVE",
                    measurement_type="direct_rssi",
                    interface=self.preferred_interface or "Wi-Fi",
                    radio_link_id="netsh-error",
                    sample_seq=self._seq,
                    valid=False,
                    error_reason=f"netsh exited with code {proc.returncode}",
                )
            reading = parse_netsh_interfaces(proc.stdout, self.preferred_interface)
            if not reading.connected or (reading.rssi_dbm is None and reading.estimated_rssi_dbm is None):
                return TelemetryIn(
                    device_id=self.device_id,
                    timestamp=now,
                    source="LAPTOP_LIVE",
                    measurement_type="direct_rssi",
                    signal_quality_percent=reading.signal_quality_percent,
                    interface=reading.interface,
                    radio_link_id=reading.radio_link_id,
                    sample_seq=self._seq,
                    valid=False,
                    error_reason=reading.error_reason or "WiFi disconnected or missing RSSI",
                )
            is_direct = reading.rssi_dbm is not None
            return TelemetryIn(
                device_id=self.device_id,
                timestamp=now,
                source="LAPTOP_LIVE",
                measurement_type="direct_rssi" if is_direct else "estimated_rssi",
                rssi_dbm=reading.rssi_dbm,
                estimated_rssi_dbm=reading.estimated_rssi_dbm,
                signal_quality_percent=reading.signal_quality_percent,
                interface=reading.interface,
                radio_link_id=reading.radio_link_id,
                sample_seq=self._seq,
                valid=True,
            )
        except subprocess.TimeoutExpired:
            return TelemetryIn(
                device_id=self.device_id,
                timestamp=now,
                source="LAPTOP_LIVE",
                measurement_type="direct_rssi",
                interface=self.preferred_interface or "Wi-Fi",
                radio_link_id="timeout",
                sample_seq=self._seq,
                valid=False,
                error_reason=f"netsh timed out after {self.timeout_sec}s",
            )
        except OSError as exc:
            return TelemetryIn(
                device_id=self.device_id,
                timestamp=now,
                source="LAPTOP_LIVE",
                measurement_type="direct_rssi",
                interface=self.preferred_interface or "Wi-Fi",
                radio_link_id="os-error",
                sample_seq=self._seq,
                valid=False,
                error_reason=f"Acquisition error: {exc.__class__.__name__}",
            )

    def measure_poll_latency_ms(self) -> tuple[TelemetryIn, float]:
        t0 = time.monotonic()
        sample = self.poll_once()
        elapsed_ms = (time.monotonic() - t0) * 1000.0
        return sample, round(elapsed_ms, 2)
