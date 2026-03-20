import { useState, useEffect, useRef, useCallback } from 'react';

const TYPEWRITER_SPEED_MS = import.meta.env.VITE_TYPEWRITER_SPEED_MS || 18;
const SCROLL_THRESHOLD_PX = import.meta.env.VITE_SCROLL_THRESHOLD_PX || 60;

/**
 * Terminal — The psychic terminal with hand-drawn SVG border and typewriter effect.
 *
 * Props:
 *  - output: string (the current text to display)
 *  - isLoading: boolean
 *  - onSubmit: (query: string) => void
 */
export default function Terminal({ output, isLoading, onSubmit }) {
    const [input, setInput] = useState('');
    const [displayedText, setDisplayedText] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const [userIsScrolling, setUserIsScrolling] = useState(false);
    const outputRef = useRef(null);
    const typewriterRef = useRef(null);

    // Check if output container is scrolled near the bottom
    const isNearBottom = useCallback(() => {
        const el = outputRef.current;
        if (!el) return true;
        return el.scrollHeight - el.scrollTop - el.clientHeight < SCROLL_THRESHOLD_PX;
    }, []);

    // Track user scroll — if they scroll up, pause auto-scroll
    const handleOutputScroll = useCallback(() => {
        setUserIsScrolling(!isNearBottom());
    }, [isNearBottom]);

    // Reset userIsScrolling when new output starts (new query submitted)
    useEffect(() => {
        setUserIsScrolling(false);
    }, [output]);

    // Typewriter effect
    useEffect(() => {
        if (!output) {
            setDisplayedText('');
            setIsTyping(false);
            return;
        }

        setIsTyping(true);
        setDisplayedText('');
        let i = 0;

        clearInterval(typewriterRef.current);
        typewriterRef.current = setInterval(() => {
            if (i < output.length) {
                setDisplayedText(output.slice(0, i + 1));
                i++;
            } else {
                clearInterval(typewriterRef.current);
                setIsTyping(false);
            }
        }, TYPEWRITER_SPEED_MS);

        return () => clearInterval(typewriterRef.current);
    }, [output]);

    // Smart auto-scroll: only if user hasn't manually scrolled up
    useEffect(() => {
        if (outputRef.current && !userIsScrolling) {
            outputRef.current.scrollTop = outputRef.current.scrollHeight;
        }
    }, [displayedText, userIsScrolling]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;
        onSubmit(input.trim());
        setInput('');
    };

    return (
        <div className="terminal-container">
            {/* Hand-drawn SVG border */}
            <svg
                className="terminal-border-svg"
                viewBox="0 0 700 500"
                preserveAspectRatio="none"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
            >
                <path
                    d="M 8 12 Q 15 4, 30 6 L 340 3 Q 360 2, 380 5 L 670 8 Q 690 10, 692 25 L 695 240 Q 696 260, 693 280 L 690 470 Q 688 490, 672 492 L 360 496 Q 340 497, 320 495 L 12 490 Q 4 488, 5 472 L 3 260 Q 2 240, 4 220 L 8 12 Z"
                    stroke="#FF0000"
                    strokeWidth="3"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    vectorEffect="non-scaling-stroke"
                    opacity="0.9"
                    strokeDasharray="8 2 16 3 10 4"
                />
                <path
                    d="M 12 16 Q 18 8, 34 10 L 345 7 Q 365 6, 385 9 L 674 12 Q 694 14, 696 29 L 699 244 Q 700 264, 697 284 L 694 474 Q 692 494, 676 496 L 364 500 Q 344 501, 324 499 L 16 494 Q 8 492, 9 476 L 7 264 Q 6 244, 8 224 L 12 16 Z"
                    stroke="#990000"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                    vectorEffect="non-scaling-stroke"
                    opacity="0.4"
                    strokeDasharray="4 6 12 2"
                />
            </svg>

            <div className="terminal-inner">
                <div className="terminal-header">
                    <span>
                        <span className="status-dot"></span>
                        HAWKINS LAB // TACTICAL TERMINAL
                    </span>
                    <span style={{ fontSize: '0.8rem', opacity: 0.5 }}>
                        v1.983
                    </span>
                </div>
                <hr className="terminal-divider" />

                <div className="terminal-output" ref={outputRef} onScroll={handleOutputScroll}>
                    {isLoading ? (
                        <span className="traversing">
                            ▓▓▓ TRAVERSING MEMORY FRAGMENTS ▓▓▓
                            <br />
                            CONNECTING SYNAPTIC PATHWAYS...
                            <br />
                            ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
                        </span>
                    ) : displayedText ? (
                        <>
                            {displayedText}
                            {isTyping && <span className="cursor-blink" />}
                        </>
                    ) : (
                        <span style={{ color: '#555', fontStyle: 'italic' }}>
                            {'> SUBJECT 011 MEMORY FRAGMENTS LOADED'}<br />
                            {'> AWAITING TACTICAL QUERY...'}<br />
                            {'> TYPE BELOW TO INITIATE GRAPH TRAVERSAL'}
                        </span>
                    )}
                </div>

                <form onSubmit={handleSubmit}>
                    <div className="terminal-input-row">
                        <span className="prompt-char">{'>'}</span>
                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            placeholder="enter tactical query..."
                            disabled={isLoading}
                            autoFocus
                        />
                        <button type="submit" disabled={isLoading || !input.trim()}>
                            {isLoading ? '...' : 'SEND'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
