from orchestrator.pipeline import Pipeline


class TestPipeline:
    def test_resolve_execution_order(self):
        pipeline = Pipeline()
        waves = pipeline.resolve_execution_order()

        # Wave 1: A1-A5 (no dependencies)
        assert set(waves[0]) == {"A1", "A2", "A3", "A4", "A5"}
        # Wave 2: A6, A7 (depend on A1-A5)
        assert set(waves[1]) == {"A6", "A7"}
        # Wave 3: A8 (depends on A6, A7)
        assert set(waves[2]) == {"A8"}

    def test_execution_order_has_three_waves(self):
        pipeline = Pipeline()
        waves = pipeline.resolve_execution_order()
        assert len(waves) == 3
