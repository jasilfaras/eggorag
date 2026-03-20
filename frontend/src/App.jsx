import { useState, useEffect } from 'react';
import Terminal from './components/Terminal';
import MindGraph from './components/MindGraph';
import Noise from './components/Noise';
import './index.css';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000';

export default function App() {
  const [graphData, setGraphData] = useState(null);
  const [output, setOutput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [highlightNodes, setHighlightNodes] = useState(new Set());
  const [highlightEdges, setHighlightEdges] = useState(new Set());
  const [error, setError] = useState(null);

  // Fetch base graph on mount
  useEffect(() => {
    const url = `${API_BASE}/graph`;
    console.log('[Graph] Fetching from', url);
    fetch(url)
      .then((res) => {
        console.log('[Graph] Response status:', res.status);
        if (!res.ok) throw new Error(`Graph fetch failed: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        console.log('[Graph] Loaded:', data.nodes?.length, 'nodes,', data.edges?.length, 'edges');
        setGraphData(data);
      })
      .catch((err) => {
        console.error('[Graph] Failed to load:', err);
        setError('SIGNAL LOST — Cannot reach backend at 127.0.0.1:8000');
      });
  }, []);

  // Handle query submission
  const handleQuery = async (query) => {
    console.log('[Query] Sending:', query);
    setIsLoading(true);
    setOutput('');
    setHighlightNodes(new Set());
    setHighlightEdges(new Set());
    setError(null);

    try {
      const res = await fetch(`${API_BASE}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });

      console.log('[Query] Response status:', res.status);

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        console.error('[Query] Error response:', errData);
        throw new Error(errData.detail || `Request failed: ${res.status}`);
      }

      const data = await res.json();
      console.log('[Query] Received:', {
        answerLength: data.answer?.length,
        nodes: data.nodes?.length,
        edges: data.edges?.length,
      });

      // Highlight traversed nodes
      const nodeSet = new Set(data.nodes.map((n) => n.id));
      setHighlightNodes(nodeSet);

      // Highlight traversed edges
      const edgeSet = new Set(
        data.edges.map((e) => `${e.source}__${e.target}`)
      );
      setHighlightEdges(edgeSet);

      // Set answer for typewriter
      setOutput(data.answer);
    } catch (err) {
      console.error('[Query] Failed:', err);
      setOutput(`[ERROR] ${err.message}\n\n> SIGNAL DEGRADED. RETRY TRANSMISSION.`);
    } finally {
      console.log('[Query] Complete');
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Layer 1: 3D Graph (background) */}
      <MindGraph
        graphData={graphData}
        highlightNodes={highlightNodes}
        highlightEdges={highlightEdges}
      />

      {/* Layer 2: Chaotic noise elements */}
      <Noise memoryCount={graphData?.nodes?.length} />

      {/* Layer 3: Terminal (foreground, center) */}
      <Terminal
        output={error || output}
        isLoading={isLoading}
        onSubmit={handleQuery}
      />
    </div>
  );
}
