import { useState } from 'react';

/**
 * Noise — Chaotic decorative elements scattered around the page.
 * Hand-scrawled red notes, spinning shapes, forbidden button, crude arrows.
 */
export default function Noise({ memoryCount }) {
    const [forbiddenClicked, setForbiddenClicked] = useState(false);
    const [forbiddenText, setForbiddenText] = useState('ABSOLUTELY DO NOT CLICK');
    const [clickCount, setClickCount] = useState(0);

    const handleForbiddenClick = () => {
        const msgs = [
            'I SAID DO NOT',
            'STOP IT',
            'THE UPSIDE DOWN SEES YOU',
            'H̷̤̓E̸̙͝ ̵̣̈́I̵̞̊S̷̰̈ ̶̖̋C̴̣̈O̶̫̊M̶̗̊I̶̜͝N̷̰̾G̷̣̈',
            'VECNA KNOWS YOUR IP',
            '011011010110100101101110011001000',
            'RUN.',
            'too late.',
            'ABSOLUTELY DO NOT CLICK',
        ];
        const next = clickCount + 1;
        setClickCount(next);
        setForbiddenClicked(true);
        setForbiddenText(msgs[next % msgs.length]);
        setTimeout(() => setForbiddenClicked(false), 800);
    };

    return (
        <div className="noise-layer">
            {/* ── Top-left: Title scrawl ─────────────── */}
            <div
                className="noise-element page-title"
                style={{ top: '20px', left: '25px' }}
            >
                FRAGMENTED
                <br />
                MEMORY
                <br />
                DECODER
                <div className="subtitle">
                    hawkins national laboratory // classified
                </div>
            </div>

            {/* ── Top-right: Forbidden button ─────────── */}
            <button
                className={`noise-element forbidden-btn ${forbiddenClicked ? 'clicked' : ''}`}
                style={{ top: '25px', right: '30px' }}
                onClick={handleForbiddenClick}
            >
                → {forbiddenText}
            </button>

            {/* ── Scattered handwritten notes ──────────── */}
            <div
                className="noise-element noise-note"
                style={{ top: '140px', left: '30px', '--rot': '-4deg' }}
            >
                she can hear us
                <br />
                through the static ◈
            </div>

            <div
                className="noise-element noise-note"
                style={{ bottom: '180px', left: '40px', '--rot': '3deg' }}
            >
                the clock is
                <br />
                the key???
            </div>

            <div
                className="noise-element noise-note white"
                style={{ top: '200px', right: '35px', '--rot': '-2deg' }}
            >
                day 9 — last
                <br />
                transmission
            </div>

            <div
                className="noise-element noise-note faded"
                style={{ bottom: '100px', right: '50px', '--rot': '5deg' }}
            >
                if you are reading this
                <br />
                it is already too late
            </div>

            <div
                className="noise-element noise-note"
                style={{ top: '50%', left: '15px', '--rot': '-6deg' }}
            >
                ↓ tunnel under
                <br />
                the school ↓
            </div>

            <div
                className="noise-element noise-note white"
                style={{ bottom: '30px', left: '50%', '--rot': '1deg', transform: 'translateX(-50%)' }}
            >
                "i am too tired to think straight"
            </div>

            {/* ── Spinning shapes ─────────────────────── */}
            <div
                className="noise-element spinner"
                style={{ top: '80px', right: '200px', '--speed': '7s' }}
            >
                ✳
            </div>

            <div
                className="noise-element spinner reverse white"
                style={{ bottom: '120px', left: '200px', '--speed': '12s' }}
            >
                ◎
            </div>

            <div
                className="noise-element spinner"
                style={{ top: '350px', left: '80px', '--speed': '5s' }}
            >
                ✦
            </div>

            <div
                className="noise-element spinner reverse"
                style={{ bottom: '250px', right: '120px', '--speed': '9s', fontSize: '1.5rem' }}
            >
                ❋
            </div>

            <div
                className="noise-element spinner white"
                style={{ top: '250px', right: '80px', '--speed': '15s', fontSize: '3rem' }}
            >
                ◌
            </div>

            {/* ── Crude circles ───────────────────────── */}
            <div
                className="noise-element crude-circle"
                style={{ bottom: '60px', left: '120px', '--size': '50px' }}
            />
            <div
                className="noise-element crude-circle"
                style={{ top: '120px', right: '100px', '--size': '30px' }}
            />

            {/* ── Static patches ──────────────────────── */}
            <div
                className="noise-element static-patch"
                style={{ top: '300px', left: '50px', '--size': '80px' }}
            />
            <div
                className="noise-element static-patch"
                style={{ bottom: '180px', right: '80px', '--size': '60px' }}
            />

            {/* ── Redacted lines ──────────────────────── */}
            <div
                className="noise-element redacted-line"
                style={{ top: '420px', left: '60px', '--w': '120px', '--rot': '2deg' }}
            />
            <div
                className="noise-element redacted-line"
                style={{ top: '432px', left: '55px', '--w': '80px', '--rot': '-1deg' }}
            />

            {/* ── Crude arrows ────────────────────────── */}
            <div
                className="noise-element crude-arrow"
                style={{ top: '130px', left: '220px', '--rot': '30deg' }}
            >
                ←
            </div>
            <div
                className="noise-element crude-arrow"
                style={{ bottom: '160px', right: '220px', '--rot': '-15deg' }}
            >
                →
            </div>

            {/* ── Memory counter ──────────────────────── */}
            <div
                className="noise-element memory-counter"
                style={{ bottom: '15px', right: '15px' }}
            >
                FRAGMENTS LOADED: {memoryCount || '??'}
            </div>

            {/* ── Crude crosses ───────────────────────── */}
            <div
                className="noise-element crude-cross"
                style={{ top: '180px', left: '160px' }}
            >
                ╳
            </div>
            <div
                className="noise-element crude-cross"
                style={{ bottom: '220px', right: '160px' }}
            >
                ╳
            </div>

            {/* ── Scattered GIFs ────────────────────────── */}

            {/* DANGER — tiny bobbing warning near forbidden button */}
            <img
                src="/danger.gif"
                alt=""
                className="noise-gif bob"
                style={{
                    top: '18px',
                    right: '270px',
                    width: '70px',
                    '--rot': '5deg',
                }}
            />
            <span
                className="gif-label"
                style={{ top: '58px', right: '268px', '--rot': '-3deg' }}
            >
                ⚠ CAUTION ⚠
            </span>

            {/* DEMOGORGON — lurking bottom-left, red-tinted & large */}
            <img
                src="/demagorgon-demogorgon.gif"
                alt=""
                className="noise-gif red-tint"
                style={{
                    bottom: '20px',
                    left: '10px',
                    width: '260px',
                    opacity: 0.85,
                    transform: 'rotate(-3deg)',
                }}
            />
            <span
                className="gif-label"
                style={{ bottom: '280px', left: '30px', '--rot': '2deg', fontSize: '1.3rem' }}
            >
                ↑ it sees you ↑
            </span>

            {/* VECNA DANCE — ghost-mode, floating top-right area */}
            <img
                src="/stranger-things-vecna-dance.gif"
                alt=""
                className="noise-gif ghost"
                style={{
                    top: '85px',
                    right: '10px',
                    width: '220px',
                    '--rot': '-2deg',
                }}
            />

            {/* MAX — mid-left, flickering, partially hidden */}
            <img
                src="/alex-constan-max4.gif"
                alt=""
                className="noise-gif flicker-gif"
                style={{
                    top: '35%',
                    left: '20px',
                    width: '180px',
                    opacity: 0.7,
                    transform: 'rotate(2deg)',
                }}
            />
            <span
                className="gif-label"
                style={{ top: 'calc(35% + 185px)', left: '25px', '--rot': '-1deg', fontSize: '1.2rem' }}
            >
                running up that hill...
            </span>

            {/* DANGER (second instance) — bottom-right, spinning slowly */}
            <img
                src="/danger.gif"
                alt=""
                className="noise-gif spin-gif"
                style={{
                    bottom: '40px',
                    right: '200px',
                    width: '50px',
                    opacity: 0.8,
                    '--speed': '10s',
                }}
            />

            {/* DEMOGORGON (second, tiny) — top center, barely visible */}
            <img
                src="/demagorgon-demogorgon.gif"
                alt=""
                className="noise-gif ghost red-tint"
                style={{
                    top: '10px',
                    left: '50%',
                    width: '100px',
                    opacity: 0.35,
                    transform: 'rotate(6deg)',
                }}
            />
        </div>
    );
}
