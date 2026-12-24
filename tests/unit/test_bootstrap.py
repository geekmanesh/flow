from flow.bootstrap import create_application


def test_create_application_sets_identity() -> None:
    application = create_application(["flow-test"])
    assert application.applicationName() == "flow"
    assert application.organizationName() == "flow"
    assert application.applicationVersion() == "0.1.0"
