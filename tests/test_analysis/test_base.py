from api.schemas import CompetitorProfile, PageType
from analysis.base import get_analysis_module


class TestAnalysisModuleRegistry:
    def test_all_modules_registered(self):
        for module_id in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]:
            module = get_analysis_module(module_id)
            assert module.module_id == module_id

    def test_unknown_module_raises(self):
        try:
            get_analysis_module("A99")
            assert False, "Should have raised ValueError"
        except ValueError:
            pass


class TestAnalysisModuleHelpers:
    def test_get_page_content_returns_content(self, sample_profile: CompetitorProfile):
        from analysis.base import AnalysisModule

        content = AnalysisModule.get_page_content(sample_profile, PageType.HOMEPAGE)
        assert "TestCo" in content

    def test_get_page_content_missing_type(self, sample_profile: CompetitorProfile):
        from analysis.base import AnalysisModule

        content = AnalysisModule.get_page_content(sample_profile, PageType.FEATURES)
        assert "No content available" in content

    def test_get_all_content(self, sample_profile: CompetitorProfile):
        from analysis.base import AnalysisModule

        content = AnalysisModule.get_all_content(sample_profile)
        assert "HOMEPAGE" in content
        assert "PRICING" in content
        assert "ABOUT" in content
