"""Tests for MindOT core functionality."""
import pytest
from src.mindot import Task, TaskDecomposition


class TestTask:
    """Test Task class."""
    
    def test_task_creation(self):
        """Test creating a basic task."""
        task = Task(title="Test Task", description="A test task")
        assert task.title == "Test Task"
        assert task.description == "A test task"
    
    def test_task_priority(self):
        """Test task priority setting."""
        task = Task(title="Test", priority=5)
        assert task.priority == 5


class TestTaskDecomposition:
    """Test TaskDecomposition class."""
    
    def test_decomposition_creation(self):
        """Test creating a decomposition."""
        decomposition = TaskDecomposition(root_task="Test task")
        assert decomposition.root_task == "Test task"
        assert len(decomposition.subtasks) == 0
    
    def test_add_subtask(self):
        """Test adding a subtask."""
        decomposition = TaskDecomposition(root_task="Test")
        subtask = Task(title="Subtask 1")
        decomposition.add_subtask(subtask)
        assert len(decomposition.subtasks) == 1
