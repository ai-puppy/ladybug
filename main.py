"""
KuzuDB MVP: Agent-Tool Knowledge Base

KuzuDB is a mature, embedded graph database with a working Explorer UI.
This demonstrates how to use KuzuDB for storing agents, tools, and their
relationships in a low-code/no-code AI platform.
"""

import kuzu
import shutil
from pathlib import Path


# =============================================================================
# PART 1: DATABASE SETUP
# =============================================================================

def setup_database(db_path: str = "knowledge.kuzu", reset: bool = True) -> tuple[kuzu.Database, kuzu.Connection]:
    """Create or connect to a KuzuDB database.

    Args:
        db_path: Path to the database file
        reset: If True, delete existing database (for demo). Set False in production.
    """
    if reset and Path(db_path).exists():
        Path(db_path).unlink()

    db = kuzu.Database(db_path)
    conn = kuzu.Connection(db)

    print(f"Database: {db_path}")
    return db, conn


def create_schema(conn: kuzu.Connection):
    """Define the graph schema: node tables and relationship tables."""

    conn.execute("""
        CREATE NODE TABLE Agent(
            id STRING PRIMARY KEY,
            name STRING,
            description STRING,
            config STRING
        )
    """)

    conn.execute("""
        CREATE NODE TABLE Tool(
            id STRING PRIMARY KEY,
            name STRING,
            description STRING,
            parameters STRING
        )
    """)

    conn.execute("""
        CREATE REL TABLE CALLS(FROM Agent TO Agent)
    """)

    conn.execute("""
        CREATE REL TABLE USES(FROM Agent TO Tool)
    """)

    print("Schema created: Agent, Tool nodes + CALLS, USES relationships")


# =============================================================================
# PART 2: INSERT DATA
# =============================================================================

def insert_sample_data(conn: kuzu.Connection):
    """Insert sample agents, tools, and their relationships."""

    # Create Tools
    conn.execute("""
        CREATE (t:Tool {
            id: 'tool_web_search',
            name: 'Web Search',
            description: 'Search the internet for information',
            parameters: '{"query": "string", "num_results": "int"}'
        })
    """)

    conn.execute("""
        CREATE (t:Tool {
            id: 'tool_calculator',
            name: 'Calculator',
            description: 'Perform mathematical calculations',
            parameters: '{"expression": "string"}'
        })
    """)

    conn.execute("""
        CREATE (t:Tool {
            id: 'tool_code_executor',
            name: 'Code Executor',
            description: 'Execute Python code safely',
            parameters: '{"code": "string", "timeout": "int"}'
        })
    """)

    conn.execute("""
        CREATE (t:Tool {
            id: 'tool_file_reader',
            name: 'File Reader',
            description: 'Read files from disk',
            parameters: '{"path": "string"}'
        })
    """)

    print("Created 4 tools")

    # Create Agents
    conn.execute("""
        CREATE (a:Agent {
            id: 'agent_orchestrator',
            name: 'Orchestrator Agent',
            description: 'Main agent that coordinates other agents',
            config: '{"model": "gpt-4", "temperature": 0.7}'
        })
    """)

    conn.execute("""
        CREATE (a:Agent {
            id: 'agent_researcher',
            name: 'Research Agent',
            description: 'Searches and gathers information',
            config: '{"model": "gpt-4", "temperature": 0.3}'
        })
    """)

    conn.execute("""
        CREATE (a:Agent {
            id: 'agent_coder',
            name: 'Coder Agent',
            description: 'Writes and executes code',
            config: '{"model": "gpt-4", "temperature": 0.2}'
        })
    """)

    conn.execute("""
        CREATE (a:Agent {
            id: 'agent_analyst',
            name: 'Analyst Agent',
            description: 'Analyzes data and provides insights',
            config: '{"model": "gpt-4", "temperature": 0.5}'
        })
    """)

    print("Created 4 agents")

    # Create CALLS relationships (Agent -> Agent)
    conn.execute("""
        MATCH (parent:Agent {id: 'agent_orchestrator'}), (child:Agent {id: 'agent_researcher'})
        CREATE (parent)-[:CALLS]->(child)
    """)

    conn.execute("""
        MATCH (parent:Agent {id: 'agent_orchestrator'}), (child:Agent {id: 'agent_coder'})
        CREATE (parent)-[:CALLS]->(child)
    """)

    conn.execute("""
        MATCH (parent:Agent {id: 'agent_orchestrator'}), (child:Agent {id: 'agent_analyst'})
        CREATE (parent)-[:CALLS]->(child)
    """)

    conn.execute("""
        MATCH (parent:Agent {id: 'agent_researcher'}), (child:Agent {id: 'agent_analyst'})
        CREATE (parent)-[:CALLS]->(child)
    """)

    print("Created CALLS relationships (agent hierarchy)")

    # Create USES relationships (Agent -> Tool)
    conn.execute("""
        MATCH (a:Agent {id: 'agent_researcher'}), (t:Tool {id: 'tool_web_search'})
        CREATE (a)-[:USES]->(t)
    """)

    conn.execute("""
        MATCH (a:Agent {id: 'agent_researcher'}), (t:Tool {id: 'tool_file_reader'})
        CREATE (a)-[:USES]->(t)
    """)

    conn.execute("""
        MATCH (a:Agent {id: 'agent_coder'}), (t:Tool {id: 'tool_code_executor'})
        CREATE (a)-[:USES]->(t)
    """)

    conn.execute("""
        MATCH (a:Agent {id: 'agent_coder'}), (t:Tool {id: 'tool_file_reader'})
        CREATE (a)-[:USES]->(t)
    """)

    conn.execute("""
        MATCH (a:Agent {id: 'agent_analyst'}), (t:Tool {id: 'tool_calculator'})
        CREATE (a)-[:USES]->(t)
    """)

    print("Created USES relationships (agent-tool connections)")


# =============================================================================
# PART 3: UPDATE DATA
# =============================================================================

def update_data(conn: kuzu.Connection):
    """Demonstrate updating existing nodes."""

    conn.execute("""
        MATCH (a:Agent {id: 'agent_orchestrator'})
        SET a.description = 'Main coordinator agent with enhanced planning capabilities'
    """)
    print("Updated Orchestrator Agent description")

    conn.execute("""
        MATCH (t:Tool {id: 'tool_web_search'})
        SET t.parameters = '{"query": "string", "num_results": "int", "safe_search": "bool"}'
    """)
    print("Updated Web Search tool parameters")


# =============================================================================
# PART 4: QUERY DATA
# =============================================================================

def query_all_agents(conn: kuzu.Connection):
    """Query 1: List all agents."""
    print("\n" + "="*60)
    print("QUERY 1: All Agents")
    print("="*60)

    result = conn.execute("""
        MATCH (a:Agent)
        RETURN a.id, a.name, a.description
    """)

    while result.has_next():
        row = result.get_next()
        print(f"  [{row[0]}] {row[1]}: {row[2]}")


def query_tools_used_by_agent(conn: kuzu.Connection, agent_id: str):
    """Query 2: Find all tools directly used by a specific agent."""
    print("\n" + "="*60)
    print(f"QUERY 2: Tools used by '{agent_id}'")
    print("="*60)

    result = conn.execute(f"""
        MATCH (a:Agent {{id: '{agent_id}'}})-[:USES]->(t:Tool)
        RETURN t.name, t.description
    """)

    found = False
    while result.has_next():
        row = result.get_next()
        print(f"  - {row[0]}: {row[1]}")
        found = True

    if not found:
        print("  (no tools found)")


def query_all_tools_including_subagents(conn: kuzu.Connection, agent_id: str):
    """Query 3: Find ALL tools used by an agent INCLUDING its sub-agents (recursive)."""
    print("\n" + "="*60)
    print(f"QUERY 3: All tools used by '{agent_id}' (including sub-agents)")
    print("="*60)

    result = conn.execute(f"""
        MATCH (root:Agent {{id: '{agent_id}'}})
        OPTIONAL MATCH (root)-[:CALLS*0..5]->(sub:Agent)-[:USES]->(t:Tool)
        RETURN DISTINCT t.name AS tool_name, sub.name AS used_by_agent
    """)

    found = False
    while result.has_next():
        row = result.get_next()
        if row[0]:  # tool exists
            print(f"  - {row[0]} (used by: {row[1]})")
            found = True

    if not found:
        print("  (no tools found)")


def query_agent_hierarchy(conn: kuzu.Connection, agent_id: str):
    """Query 4: Find the complete sub-agent hierarchy."""
    print("\n" + "="*60)
    print(f"QUERY 4: Sub-agent hierarchy for '{agent_id}'")
    print("="*60)

    result = conn.execute(f"""
        MATCH (root:Agent {{id: '{agent_id}'}})-[:CALLS*1..5]->(sub:Agent)
        RETURN DISTINCT sub.name, sub.description
    """)

    found = False
    while result.has_next():
        row = result.get_next()
        print(f"  -> {row[0]}: {row[1]}")
        found = True

    if not found:
        print("  (no sub-agents)")


def query_agents_using_tool(conn: kuzu.Connection, tool_id: str):
    """Query 5: Find all agents that use a specific tool."""
    print("\n" + "="*60)
    print(f"QUERY 5: Agents using tool '{tool_id}'")
    print("="*60)

    result = conn.execute(f"""
        MATCH (a:Agent)-[:USES]->(t:Tool {{id: '{tool_id}'}})
        RETURN a.name, a.description
    """)

    found = False
    while result.has_next():
        row = result.get_next()
        print(f"  - {row[0]}: {row[1]}")
        found = True

    if not found:
        print("  (no agents found)")


def query_path_between_agents(conn: kuzu.Connection, from_id: str, to_id: str):
    """Query 6: Find the shortest call path between two agents."""
    print("\n" + "="*60)
    print(f"QUERY 6: Call path from '{from_id}' to '{to_id}'")
    print("="*60)

    result = conn.execute(f"""
        MATCH p = (a:Agent {{id: '{from_id}'}})-[:CALLS* SHORTEST]->(b:Agent {{id: '{to_id}'}})
        RETURN properties(nodes(p), 'name') AS path
    """)

    found = False
    while result.has_next():
        row = result.get_next()
        path = row[0]
        print(f"  {' -> '.join(path)}")
        found = True

    if not found:
        print("  (no path found)")


# =============================================================================
# PART 5: PRODUCTION PATTERNS (KnowledgeBase wrapper)
# =============================================================================

class KnowledgeBase:
    """
    A wrapper class for production use.
    Encapsulates common operations for managing agents and tools.
    """

    def __init__(self, db_path: str = "knowledge.kuzu"):
        self.db = kuzu.Database(db_path)
        self.conn = kuzu.Connection(self.db)

    def add_agent(self, id: str, name: str, description: str, config: str = "{}"):
        """Add or update an agent in the knowledge base (upsert)."""
        self.conn.execute(f"""
            MERGE (a:Agent {{id: '{id}'}})
            ON CREATE SET a.name = '{name}', a.description = '{description}', a.config = '{config}'
            ON MATCH SET a.name = '{name}', a.description = '{description}', a.config = '{config}'
        """)

    def add_tool(self, id: str, name: str, description: str, parameters: str = "{}"):
        """Add or update a tool in the knowledge base (upsert)."""
        self.conn.execute(f"""
            MERGE (t:Tool {{id: '{id}'}})
            ON CREATE SET t.name = '{name}', t.description = '{description}', t.parameters = '{parameters}'
            ON MATCH SET t.name = '{name}', t.description = '{description}', t.parameters = '{parameters}'
        """)

    def connect_agent_to_subagent(self, parent_id: str, child_id: str):
        """Create a CALLS relationship between agents (idempotent)."""
        self.conn.execute(f"""
            MATCH (parent:Agent {{id: '{parent_id}'}}), (child:Agent {{id: '{child_id}'}})
            MERGE (parent)-[:CALLS]->(child)
        """)

    def connect_agent_to_tool(self, agent_id: str, tool_id: str):
        """Create a USES relationship between an agent and a tool (idempotent)."""
        self.conn.execute(f"""
            MATCH (a:Agent {{id: '{agent_id}'}}), (t:Tool {{id: '{tool_id}'}})
            MERGE (a)-[:USES]->(t)
        """)

    def get_agent_tools(self, agent_id: str, include_subagents: bool = False) -> list:
        """Get all tools used by an agent, optionally including sub-agents."""
        if include_subagents:
            result = self.conn.execute(f"""
                MATCH (root:Agent {{id: '{agent_id}'}})
                OPTIONAL MATCH (root)-[:CALLS*0..10]->(sub:Agent)-[:USES]->(t:Tool)
                RETURN DISTINCT t.id, t.name, t.description, t.parameters
            """)
        else:
            result = self.conn.execute(f"""
                MATCH (a:Agent {{id: '{agent_id}'}})-[:USES]->(t:Tool)
                RETURN t.id, t.name, t.description, t.parameters
            """)

        tools = []
        while result.has_next():
            row = result.get_next()
            if row[0] is not None:
                tools.append({
                    "id": row[0], "name": row[1],
                    "description": row[2], "parameters": row[3]
                })
        return tools

    def get_subagents(self, agent_id: str) -> list:
        """Get all sub-agents of an agent (recursively)."""
        result = self.conn.execute(f"""
            MATCH (root:Agent {{id: '{agent_id}'}})-[:CALLS*1..10]->(sub:Agent)
            RETURN DISTINCT sub.id, sub.name, sub.description
        """)

        agents = []
        while result.has_next():
            row = result.get_next()
            agents.append({"id": row[0], "name": row[1], "description": row[2]})
        return agents


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("="*60)
    print("KuzuDB MVP: Agent-Tool Knowledge Base")
    print("="*60)

    # Setup
    db, conn = setup_database()
    create_schema(conn)

    # Insert data
    print("\n--- Inserting Sample Data ---")
    insert_sample_data(conn)

    # Update data
    print("\n--- Updating Data ---")
    update_data(conn)

    # Run queries
    print("\n--- Running Queries ---")
    query_all_agents(conn)
    query_tools_used_by_agent(conn, "agent_researcher")
    query_all_tools_including_subagents(conn, "agent_orchestrator")
    query_agent_hierarchy(conn, "agent_orchestrator")
    query_agents_using_tool(conn, "tool_file_reader")
    query_path_between_agents(conn, "agent_orchestrator", "agent_analyst")

    # Demonstrate production wrapper
    print("\n" + "="*60)
    print("PRODUCTION PATTERN: Using KnowledgeBase wrapper")
    print("="*60)

    kb = KnowledgeBase("knowledge.kuzu")

    tools = kb.get_agent_tools("agent_orchestrator", include_subagents=True)
    print(f"\nAll tools accessible to Orchestrator (including sub-agents):")
    for tool in tools:
        print(f"  - {tool['name']}")

    subagents = kb.get_subagents("agent_orchestrator")
    print(f"\nAll sub-agents of Orchestrator:")
    for agent in subagents:
        print(f"  - {agent['name']}")

    print("\n" + "="*60)
    print("MVP Complete! Database saved to: knowledge.kuzu")
    print("="*60)
    print("\nTo visualize in Explorer, run:")
    print("  docker run -p 8790:8000 -v $(pwd):/database -e KUZU_FILE=knowledge.kuzu --rm kuzudb/explorer:latest")
    print("  Then open: http://localhost:8790")


if __name__ == "__main__":
    main()
