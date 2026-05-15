"""
Agentic AI Framework - Autonomous Agent System
A lightweight Python implementation for creating intelligent agents
"""

import json
from typing import Any, Callable, Dict, List, Optional
from abc import ABC, abstractmethod


class Tool:
    """Tool that an agent can use

    Supports default arguments so tools can be executed without explicit params.
    """
    def __init__(self, name: str, description: str, func: Callable, default_args: Optional[Dict[str, Any]] = None):
        self.name = name
        self.description = description
        self.func = func
        self.default_args = default_args or {}
    
    def execute(self, **kwargs) -> str:
        # Merge provided kwargs over defaults
        params = {**self.default_args, **kwargs}
        try:
            result = self.func(**params)
            return str(result)
        except TypeError as e:
            return f"TypeError: {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"


class Memory:
    """Agent memory system"""
    def __init__(self):
        self.short_term: List[Dict[str, Any]] = []
        self.long_term: Dict[str, Any] = {}
    
    def add_memory(self, key: str, value: Any, long_term: bool = False):
        if long_term:
            self.long_term[key] = value
        else:
            self.short_term.append({key: value})
    
    def recall(self, key: str) -> Optional[Any]:
        return self.long_term.get(key)
    
    def clear_short_term(self):
        self.short_term = []


class Agent(ABC):
    """Base Agent Class"""
    def __init__(self, name: str, tools: Optional[List[Tool]] = None):
        self.name = name
        self.tools = {tool.name: tool for tool in (tools or [])}
        self.memory = Memory()
        self.task_history: List[str] = []
    
    @abstractmethod
    def think(self, task: str) -> Dict[str, Any]:
        """Agent reasoning process"""
        pass
    
    @abstractmethod
    def act(self, action: Dict[str, Any]) -> str:
        """Execute action"""
        pass
    
    def execute_task(self, task: str) -> str:
        """Execute a complete task"""
        self.memory.add_memory("current_task", task)
        self.task_history.append(task)
        
        # Think phase
        thought = self.think(task)
        
        # Act phase
        result = self.act(thought)
        
        self.memory.add_memory("last_result", result, long_term=True)
        return result
    
    def add_tool(self, tool: Tool):
        """Add a tool to the agent"""
        self.tools[tool.name] = tool


class SimpleAgent(Agent):
    """Simple autonomous agent"""
    
    def think(self, task: str) -> Dict[str, Any]:
        """Simple reasoning: identify task and required tools"""
        return {
            "task": task,
            # By default ask to use all available tools; a real agent would be selective
            "tools_needed": list(self.tools.keys()),
            "plan": f"Execute task: {task}",
            # optional tool-specific params
            "tool_params": {}
        }
    
    def act(self, action: Dict[str, Any]) -> str:
        """Execute the action"""
        task = action.get("task", "")
        tool_params: Dict[str, Dict[str, Any]] = action.get("tool_params", {})
        results: List[str] = []
        
        for tool_name in action.get("tools_needed", []):
            tool = self.tools.get(tool_name)
            if tool:
                params = tool_params.get(tool_name, {})
                result = tool.execute(**params)
                results.append(f"{tool_name}: {result}")
        
        return "\n".join(results) if results else f"Completed: {task}"


class PlanningAgent(Agent):
    """Agent that plans before executing"""
    
    def think(self, task: str) -> Dict[str, Any]:
        """Create a multi-step plan"""
        steps = [
            f"Analyze: {task}",
            "Identify required tools",
            "Execute in sequence",
            "Verify results"
        ]
        return {
            "task": task,
            "steps": steps,
            "step_index": 0
        }
    
    def act(self, action: Dict[str, Any]) -> str:
        """Execute plan step by step"""
        steps = action.get("steps", [])
        results: List[str] = []
        
        for i, step in enumerate(steps, 1):
            results.append(f"Step {i}: {step}")
            # Execute tools if available
            for tool in self.tools.values():
                # Use tool's defaults; a planner could provide params per step
                result = tool.execute()
                results.append(f"  └─ {tool.name}: {result}")
        
        return "\n".join(results)


class MultiAgent:
    """Multi-agent orchestrator"""
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
    
    def register_agent(self, agent: Agent):
        """Register an agent"""
        self.agents[agent.name] = agent
    
    def delegate_task(self, agent_name: str, task: str) -> str:
        """Delegate task to specific agent"""
        if agent_name not in self.agents:
            return f"Agent {agent_name} not found"
        
        return self.agents[agent_name].execute_task(task)
    
    def broadcast_task(self, task: str) -> Dict[str, str]:
        """Send task to all agents"""
        results: Dict[str, str] = {}
        for name, agent in self.agents.items():
            results[name] = agent.execute_task(task)
        return results


# Example Tools
def calculate(a: int, b: int, operation: str = "add") -> int:
    """Perform calculation"""
    if operation == "add":
        return a + b
    elif operation == "multiply":
        return a * b
    return a - b


def fetch_data(source: str = "api") -> str:
    """Fetch data from source"""
    return f"Data fetched from {source}"


def process_data(data: str = "") -> str:
    """Process data"""
    return f"Processed: {data}"


# Usage Example
if __name__ == "__main__":
    # Create tools with sensible defaults so they can be called without params
    calc_tool = Tool("calculator", "Perform math operations", calculate, default_args={"a": 2, "b": 3, "operation": "add"})
    fetch_tool = Tool("data_fetcher", "Fetch data", fetch_data, default_args={"source": "api"})
    process_tool = Tool("processor", "Process data", process_data, default_args={"data": "sample payload"})
    
    # Create agents
    simple_agent = SimpleAgent("SimpleBot", [calc_tool, fetch_tool])
    planning_agent = PlanningAgent("PlannerBot", [fetch_tool, process_tool])
    
    # Multi-agent orchestration
    multi_agent = MultiAgent()
    multi_agent.register_agent(simple_agent)
    multi_agent.register_agent(planning_agent)
    
    # Execute tasks
    print("=== Simple Agent ===")
    print(simple_agent.execute_task("Calculate and fetch data"))
    
    print("\n=== Planning Agent ===")
    print(planning_agent.execute_task("Fetch and process data"))
    
    print("\n=== Multi-Agent Broadcast ===")
    results = multi_agent.broadcast_task("Execute assigned tasks")
    for agent_name, result in results.items():
        print(f"{agent_name}:\n{result}\n")
