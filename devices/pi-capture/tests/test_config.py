from pi_capture.config import Frame, Settings


def test_frame_calculations():
    settings = Settings(sample_rate=16000, frame_ms=40)
    assert settings.frame_samples == 640
    assert settings.frame_size_bytes == 1280


def test_settings_validation_accepts_long_name():
    settings = Settings(device_name="BoomMic")
    settings.validate()


def test_settings_validation_rejects_short_name():
    settings = Settings(device_name="ab")
    try:
        settings.validate()
    except Exception as error:
        assert "device name too short" in str(error)
    else:  # pragma: no cover
        raise AssertionError("Expected validation error")


def test_frame_as_dict():
    payload = b"\x00\x01"
    frame = Frame(sequence=1, timestamp=0.5, payload=payload)
    assert frame.as_dict() == {"sequence": "1", "timestamp": "0.500000", "payload_bytes": "2"}
