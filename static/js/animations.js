// Cyberwar Animations and Visual Effects

// Initialize loading screen animation
document.addEventListener('DOMContentLoaded', function() {
    // Animate loading progress
    const loadingProgress = document.querySelector('.loading-progress');
    if (loadingProgress) {
        setTimeout(() => {
            loadingProgress.style.width = '100%';
        }, 500);
    }
    
    // Initialize particle effects
    initParticleEffects();
    
    // Initialize glitch effects
    initGlitchEffects();
});

// Particle effect system
function initParticleEffects() {
    const particleContainer = document.createElement('div');
    particleContainer.className = 'particle-container';
    particleContainer.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    `;
    document.body.appendChild(particleContainer);
    
    // Create floating particles
    for (let i = 0; i < 20; i++) {
        createParticle(particleContainer);
    }
}

function createParticle(container) {
    const particle = document.createElement('div');
    particle.style.cssText = `
        position: absolute;
        width: 2px;
        height: 2px;
        background: rgba(0, 212, 255, 0.6);
        border-radius: 50%;
        animation: float ${5 + Math.random() * 10}s linear infinite;
        left: ${Math.random() * 100}vw;
        top: ${Math.random() * 100}vh;
        box-shadow: 0 0 6px rgba(0, 212, 255, 0.8);
    `;
    
    container.appendChild(particle);
    
    // Remove and recreate particle after animation
    setTimeout(() => {
        if (particle.parentNode) {
            particle.remove();
            createParticle(container);
        }
    }, (5 + Math.random() * 10) * 1000);
}

// Add CSS animation for particles
const particleStyle = document.createElement('style');
particleStyle.textContent = `
    @keyframes float {
        0% {
            transform: translateY(100vh) translateX(0px);
            opacity: 0;
        }
        10% {
            opacity: 1;
        }
        90% {
            opacity: 1;
        }
        100% {
            transform: translateY(-100px) translateX(${Math.random() * 200 - 100}px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(particleStyle);

// Glitch effects for dramatic moments
function initGlitchEffects() {
    // Add glitch effect to logo occasionally
    setInterval(() => {
        if (Math.random() < 0.1) { // 10% chance every interval
            applyGlitchEffect('.logo-text');
        }
    }, 5000);
}

function applyGlitchEffect(selector) {
    const element = document.querySelector(selector);
    if (!element) return;
    
    element.style.animation = 'glitch 0.3s ease-in-out';
    
    setTimeout(() => {
        element.style.animation = '';
    }, 300);
}

// Add glitch animation CSS
const glitchStyle = document.createElement('style');
glitchStyle.textContent = `
    @keyframes glitch {
        0% { transform: translate(0); }
        20% { transform: translate(-2px, 2px); }
        40% { transform: translate(-2px, -2px); }
        60% { transform: translate(2px, 2px); }
        80% { transform: translate(2px, -2px); }
        100% { transform: translate(0); }
    }
`;
document.head.appendChild(glitchStyle);

// Network visualization effects
function animateNetworkTraffic() {
    const connections = document.querySelectorAll('.infra-connection');
    connections.forEach(conn => {
        // Add pulsing effect to show data flow
        conn.style.animation = 'dataFlow 2s linear infinite';
        
        setTimeout(() => {
            conn.style.animation = '';
        }, 2000);
    });
}

// Attack visualization
function visualizeAttack(sourceNode, targetNode) {
    const source = document.querySelector(`[title="${sourceNode}"]`);
    const target = document.querySelector(`[title="${targetNode}"]`);
    
    if (!source || !target) return;
    
    // Create attack beam
    const beam = document.createElement('div');
    beam.style.cssText = `
        position: absolute;
        height: 3px;
        background: linear-gradient(90deg, var(--red-primary), transparent);
        z-index: 10;
        animation: attackBeam 1s ease-out;
    `;
    
    const sourceRect = source.getBoundingClientRect();
    const targetRect = target.getBoundingClientRect();
    const container = source.parentElement.getBoundingClientRect();
    
    const dx = targetRect.left - sourceRect.left;
    const dy = targetRect.top - sourceRect.top;
    const length = Math.sqrt(dx * dx + dy * dy);
    const angle = Math.atan2(dy, dx) * 180 / Math.PI;
    
    beam.style.left = `${(sourceRect.left - container.left) / container.width * 100}%`;
    beam.style.top = `${(sourceRect.top - container.top) / container.height * 100}%`;
    beam.style.width = `${length / container.width * 100}%`;
    beam.style.transform = `rotate(${angle}deg)`;
    beam.style.transformOrigin = '0 50%';
    
    source.parentElement.appendChild(beam);
    
    // Remove beam after animation
    setTimeout(() => {
        beam.remove();
    }, 1000);
    
    // Add impact effect to target
    target.style.animation = 'compromisedPulse 2s ease-in-out';
    setTimeout(() => {
        target.style.animation = '';
    }, 2000);
}

// Add attack beam animation
const attackStyle = document.createElement('style');
attackStyle.textContent = `
    @keyframes attackBeam {
        0% {
            width: 0%;
            opacity: 1;
        }
        50% {
            opacity: 1;
        }
        100% {
            width: 100%;
            opacity: 0;
        }
    }
`;
document.head.appendChild(attackStyle);

// Screen shake effect for critical events
function shakeScreen(intensity = 1) {
    const body = document.body;
    body.style.animation = `shake ${0.5 * intensity}s ease-in-out`;
    
    setTimeout(() => {
        body.style.animation = '';
    }, 500 * intensity);
}

// Add shake animation
const shakeStyle = document.createElement('style');
shakeStyle.textContent = `
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
        20%, 40%, 60%, 80% { transform: translateX(5px); }
    }
`;
document.head.appendChild(shakeStyle);

// Matrix-style code rain effect (optional, for dramatic moments)
function createCodeRain() {
    const canvas = document.createElement('canvas');
    canvas.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 0;
        opacity: 0.1;
    `;
    
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    const ctx = canvas.getContext('2d');
    const chars = '01アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン';
    const fontSize = 14;
    const columns = canvas.width / fontSize;
    const drops = Array(Math.floor(columns)).fill(1);
    
    function draw() {
        ctx.fillStyle = 'rgba(10, 10, 10, 0.05)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        ctx.fillStyle = 'rgba(0, 212, 255, 0.8)';
        ctx.font = `${fontSize}px monospace`;
        
        for (let i = 0; i < drops.length; i++) {
            const text = chars[Math.floor(Math.random() * chars.length)];
            ctx.fillText(text, i * fontSize, drops[i] * fontSize);
            
            if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
                drops[i] = 0;
            }
            drops[i]++;
        }
    }
    
    document.body.appendChild(canvas);
    const interval = setInterval(draw, 50);
    
    // Remove after 10 seconds
    setTimeout(() => {
        clearInterval(interval);
        canvas.remove();
    }, 10000);
}

// Export functions for use in other scripts
window.CyberAnimations = {
    animateNetworkTraffic,
    visualizeAttack,
    shakeScreen,
    createCodeRain,
    applyGlitchEffect
};
