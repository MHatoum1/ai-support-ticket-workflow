from models.preprocessing import PreprocessInput
from core.preprocessing import PreprocessingPipeline


def test_preprocessing_cleanup_and_signature_removal() -> None:
    pipeline = PreprocessingPipeline()
    result = pipeline.process(
        PreprocessInput(
            ticket_id="T1",
            subject="  Login error  ",
            description="Issue: Cannot login\n\nThanks,\nCustomer",
        )
    )

    assert result.clean_subject == "Login error"
    assert "Thanks" not in result.clean_description


def test_preprocessing_language_detection_and_heuristic_translation() -> None:
    pipeline = PreprocessingPipeline()
    result = pipeline.process(
        PreprocessInput(
            ticket_id="T2",
            subject="Hola",
            description="Error en produccion para cuenta enterprise",
        )
    )

    assert result.language == "es"
    assert result.translation_applied is True
    assert "production" in result.clean_description.lower()


def test_preprocessing_section_extraction() -> None:
    pipeline = PreprocessingPipeline()
    result = pipeline.process(
        PreprocessInput(
            ticket_id="T3",
            subject="API failure",
            description=(
                "Issue: webhook calls fail\n"
                "Impact: all tenants blocked\n"
                "Steps: open app and trigger sync\n"
                "Environment: Prod"
            ),
        )
    )

    assert result.sections["issue"] == "webhook calls fail"
    assert result.sections["impact"] == "all tenants blocked"
    assert result.sections["environment"].lower() == "prod"


