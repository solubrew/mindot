"""Tests for mindot MCDA module."""

import pytest
from mindot.mcda import MCDA


class TestMCDA:
    """Test MCDA (Multi-Criteria Decision Analysis) class."""

    def test_init(self):
        """Test initialization."""
        criteria = ['cost', 'quality', 'time']
        mcda = MCDA(criteria=criteria)
        assert mcda.criteria == criteria

    def test_add_alternative(self):
        """Test adding alternatives."""
        mcda = MCDA(criteria=['cost', 'quality'])
        mcda.add_alternative('alt1', {'cost': 10, 'quality': 8})
        assert 'alt1' in mcda.alternatives

    def test_rank(self):
        """Test ranking alternatives."""
        mcda = MCDA(criteria=['cost', 'quality'])
        mcda.add_alternative('alt1', {'cost': 10, 'quality': 8})
        mcda.add_alternative('alt2', {'cost': 5, 'quality': 6})
        scores = mcda.rank()
        assert scores is not None
        assert len(scores) == 2

    def test_weights(self):
        """Test setting criteria weights."""
        mcda = MCDA(criteria=['cost', 'quality'])
        mcda.set_weights({'cost': 0.6, 'quality': 0.4})
        assert mcda.weights['cost'] == 0.6


class TestMCDAMethods:
    """Test MCDA methods."""

    def test_topsis(self):
        """Test TOPSIS method."""
        from mindot.mcda import TOPSIS
        topsis = TOPSIS()
        assert topsis is not None

    def test_ahp(self):
        """Test AHP method."""
        from mindot.mcda import AHP
        ahp = AHP()
        assert ahp is not None

    def test_electre(self):
        """Test ELECTRE method."""
        from mindot.mcda import ELECTRE
        electre = ELECTRE()
        assert electre is not None
