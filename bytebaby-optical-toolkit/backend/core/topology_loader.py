import json
import networkx as nx
from typing import Dict, Any, Optional
from pathlib import Path
from utils.logger import get_logger
from models.schemas import Topology

logger = get_logger(__name__)

def load_topology_from_json(file_path: Path) -> nx.DiGraph:
    """Load optical network topology from JSON file into NetworkX graph.
    
    Creates a directed graph representing amplifier connectivity and spans.
    Nodes represent network elements, edges represent fiber spans.
    
    Args:
        file_path: Path to JSON topology file
        
    Returns:
        NetworkX DiGraph representing the topology
        
    Raises:
        FileNotFoundError: If topology file doesn't exist
        ValueError: If JSON structure is invalid
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Topology file not found: {file_path}")
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        topology = Topology(**data)
        graph = nx.DiGraph()
        
        # Add nodes
        for node in topology.nodes:
            graph.add_node(node.id, 
                         type=node.type,
                         latitude=node.latitude,
                         longitude=node.longitude)
        
        # Add edges (spans)
        for link in topology.links:
            graph.add_edge(link.source, link.target,
                         span_length=link.span_length,
                         fiber_type=link.fiber_type)
        
        logger.info(f"Loaded topology with {len(graph.nodes)} nodes and {len(graph.edges)} spans")
        return graph
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in topology file {file_path}: {e}")
        raise ValueError(f"Invalid topology JSON: {e}")
    except Exception as e:
        logger.error(f"Failed to load topology from {file_path}: {e}")
        raise

def get_span_neighbors(graph: nx.DiGraph, node_id: str) -> Dict[str, Any]:
    """Get neighboring spans for a given node.
    
    Args:
        graph: Topology graph
        node_id: Node identifier
        
    Returns:
        Dictionary with 'upstream' and 'downstream' span info
    """
    upstream = []
    downstream = []
    
    for pred in graph.predecessors(node_id):
        upstream.append({
            'source': pred,
            'target': node_id,
            'length': graph[pred][node_id].get('span_length'),
            'fiber_type': graph[pred][node_id].get('fiber_type')
        })
    
    for succ in graph.successors(node_id):
        downstream.append({
            'source': node_id,
            'target': succ,
            'length': graph[node_id][succ].get('span_length'),
            'fiber_type': graph[node_id][succ].get('fiber_type')
        })
    
    return {
        'upstream': upstream,
        'downstream': downstream
    }