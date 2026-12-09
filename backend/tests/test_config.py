from sanchay.config import settings


def test_default_database_url_is_sqlite():
    assert settings.database_url.startswith("sqlite:///")


def test_demand_proposal_write_defaults_disabled():
    assert settings.demand_proposal_write_enabled is False
