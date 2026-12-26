from app.core.config import Settings


def test_default_settings():
    settings = Settings(_env_file=None)

    assert settings.app_name == "AgentGuard"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.debug is False


def test_custom_settings():
    settings = Settings(
        _env_file=None,
        app_name="AgentGuard Test",
        environment="testing",
        debug=True,
    )

    assert settings.app_name == "AgentGuard Test"
    assert settings.environment == "testing"
    assert settings.debug is True
