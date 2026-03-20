import { useRef, useEffect, useCallback, useMemo } from 'react';
import ForceGraph3D from 'react-force-graph-3d';
import * as THREE from 'three';

/**
 * MindGraph — 3D force-directed graph of Eleven's memory fragments.
 *
 * Props:
 *  - graphData: { nodes: [...], edges: [...] } — full graph from /graph
 *  - highlightNodes: Set<string> — node IDs to highlight (from query result)
 *  - highlightEdges: Set<string> — edge keys "source__target" to highlight
 */
export default function MindGraph({ graphData, highlightNodes, highlightEdges }) {
    const fgRef = useRef();

    // Convert API format to force-graph format
    const data = useMemo(() => {
        if (!graphData || !graphData.nodes) return { nodes: [], links: [] };

        const nodes = graphData.nodes.map((n) => ({
            id: n.id,
            day: n.day,
            text: n.text,
            locations: n.locations,
            entities: n.entities,
        }));

        const links = graphData.edges.map((e) => ({
            source: e.source,
            target: e.target,
            type: e.type,
            label: e.label,
        }));

        return { nodes, links };
    }, [graphData]);

    // Camera setup
    useEffect(() => {
        if (fgRef.current) {
            fgRef.current.cameraPosition({ z: 350 });
            // Slow auto-rotation
            const controls = fgRef.current.controls();
            if (controls) {
                controls.autoRotate = true;
                controls.autoRotateSpeed = 0.4;
            }
        }
    }, [data]);

    // Custom node rendering
    const nodeThreeObject = useCallback(
        (node) => {
            const isHighlighted = highlightNodes && highlightNodes.has(node.id);
            const size = isHighlighted ? 6 : 3;
            const color = isHighlighted ? 0xff0000 : 0x993333;

            // Mix geometric shapes based on day for variety
            const dayMod = node.day % 4;
            let geometry;
            if (dayMod === 0) {
                geometry = new THREE.OctahedronGeometry(size);
            } else if (dayMod === 1) {
                geometry = new THREE.TetrahedronGeometry(size);
            } else if (dayMod === 2) {
                geometry = new THREE.BoxGeometry(size * 1.2, size * 1.2, size * 1.2);
            } else {
                geometry = new THREE.IcosahedronGeometry(size);
            }

            const material = new THREE.MeshBasicMaterial({
                color,
                wireframe: !isHighlighted,
                transparent: true,
                opacity: isHighlighted ? 1.0 : 0.5,
            });

            const mesh = new THREE.Mesh(geometry, material);

            // Add glow for highlighted nodes
            if (isHighlighted) {
                const glowGeometry = new THREE.SphereGeometry(size * 2, 8, 8);
                const glowMaterial = new THREE.MeshBasicMaterial({
                    color: 0xff0000,
                    transparent: true,
                    opacity: 0.15,
                });
                const glow = new THREE.Mesh(glowGeometry, glowMaterial);
                mesh.add(glow);
            }

            return mesh;
        },
        [highlightNodes]
    );

    // Edge key helper
    const edgeKey = (source, target) => {
        const s = typeof source === 'object' ? source.id : source;
        const t = typeof target === 'object' ? target.id : target;
        return `${s}__${t}`;
    };

    const linkColor = useCallback(
        (link) => {
            if (!highlightEdges) return '#33111166';
            const key1 = edgeKey(link.source, link.target);
            const key2 = edgeKey(link.target, link.source);
            if (highlightEdges.has(key1) || highlightEdges.has(key2)) {
                return '#FF0000';
            }
            return '#33111166';
        },
        [highlightEdges]
    );

    const linkWidth = useCallback(
        (link) => {
            if (!highlightEdges) return 0.5;
            const key1 = edgeKey(link.source, link.target);
            const key2 = edgeKey(link.target, link.source);
            if (highlightEdges.has(key1) || highlightEdges.has(key2)) {
                return 2.5;
            }
            return 0.5;
        },
        [highlightEdges]
    );

    const linkOpacity = useCallback(
        (link) => {
            if (!highlightEdges) return 0.15;
            const key1 = edgeKey(link.source, link.target);
            const key2 = edgeKey(link.target, link.source);
            if (highlightEdges.has(key1) || highlightEdges.has(key2)) {
                return 0.9;
            }
            return 0.15;
        },
        [highlightEdges]
    );

    // Node label
    const nodeLabel = useCallback((node) => {
        return `<div style="
      background: #0a0a0a;
      border: 1px solid #FF0000;
      padding: 6px 10px;
      font-family: 'VT323', monospace;
      font-size: 13px;
      color: #e0e0e0;
      max-width: 300px;
      box-shadow: 0 0 10px rgba(255,0,0,0.3);
    ">
      <strong style="color:#FF0000">[${node.id}] Day ${node.day}</strong><br/>
      ${node.text}
    </div>`;
    }, []);

    if (data.nodes.length === 0) return null;

    return (
        <div className="graph-layer">
            <ForceGraph3D
                ref={fgRef}
                graphData={data}
                nodeThreeObject={nodeThreeObject}
                nodeLabel={nodeLabel}
                linkColor={linkColor}
                linkWidth={linkWidth}
                linkOpacity={linkOpacity}
                linkDirectionalParticles={(link) => {
                    if (!highlightEdges) return 0;
                    const key1 = edgeKey(link.source, link.target);
                    const key2 = edgeKey(link.target, link.source);
                    return (highlightEdges.has(key1) || highlightEdges.has(key2)) ? 3 : 0;
                }}
                linkDirectionalParticleColor={() => '#FF0000'}
                linkDirectionalParticleWidth={2}
                backgroundColor="rgba(0,0,0,0)"
                showNavInfo={false}
                enableNodeDrag={false}
                warmupTicks={80}
                cooldownTime={3000}
                d3AlphaDecay={0.03}
                d3VelocityDecay={0.4}
            />
        </div>
    );
}
