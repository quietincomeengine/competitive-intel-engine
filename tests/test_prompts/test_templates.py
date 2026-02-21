from pathlib import Path

from jinja2 import Environment, FileSystemLoader

PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent / "prompts"


class TestPromptTemplates:
    """Verify all prompt templates render without errors."""

    def setup_method(self):
        self.env = Environment(
            loader=FileSystemLoader(str(PROMPTS_DIR)),
            keep_trailing_newline=True,
            undefined=__import__("jinja2").DebugUndefined,
        )

    def test_system_template_renders(self):
        template = self.env.get_template("system.jinja2")
        result = template.render(industry="B2B SaaS")
        assert "competitive intelligence" in result.lower()
        assert "B2B SaaS" in result

    def test_all_templates_exist(self):
        expected = [
            "system.jinja2",
            "p1_overview.jinja2",
            "p2_pricing.jinja2",
            "p3_messaging.jinja2",
            "p4_audience.jinja2",
            "p5_funnel.jinja2",
            "p6_swot.jinja2",
            "p7_differentiation.jinja2",
            "p8_market_gaps.jinja2",
        ]
        for name in expected:
            path = PROMPTS_DIR / name
            assert path.exists(), f"Missing template: {name}"

    def test_p1_overview_renders(self):
        template = self.env.get_template("p1_overview.jinja2")
        result = template.render(
            competitors=[
                {
                    "company_name": "Acme",
                    "homepage_content": "Welcome to Acme",
                    "about_page_content": "About Acme",
                }
            ]
        )
        assert "Acme" in result
        assert "Company Overview" in result

    def test_p8_market_gaps_renders(self):
        template = self.env.get_template("p8_market_gaps.jinja2")
        result = template.render(
            A6_output="SWOT content here",
            A7_output="Matrix content here",
            industry="FinTech",
        )
        assert "SWOT content here" in result
        assert "FinTech" in result
