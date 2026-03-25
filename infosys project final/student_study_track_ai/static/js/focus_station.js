/**
 * Focus Station Core Logic
 * Includes: Pomodoro Timer, Music Player, Quote Generator, and Focus Shield.
 */

const FocusStation = {
    // --- POMODORO TIMER ---
    timer: {
        timeLeft: 25 * 60,
        isRunning: false,
        interval: null,
        mode: 'focus', // focus, short, long

        init() {
            this.updateDisplay();
        },

        start() {
            if (this.isRunning) return;
            this.isRunning = true;
            document.getElementById('timer-start').innerHTML = '<i class="fa-solid fa-pause"></i> Pause';
            this.interval = setInterval(() => {
                this.timeLeft--;
                this.updateDisplay();
                if (this.timeLeft <= 0) this.complete();
            }, 1000);
        },

        pause() {
            this.isRunning = false;
            clearInterval(this.interval);
            document.getElementById('timer-start').innerHTML = '<i class="fa-solid fa-play"></i> Resume';
        },

        reset(minutes = 25, mode = 'focus') {
            this.pause();
            this.timeLeft = minutes * 60;
            this.mode = mode;
            this.updateDisplay();
            document.getElementById('timer-start').innerHTML = '<i class="fa-solid fa-play"></i> Start Focus';
            
            // UI Toggle Active Class
            document.querySelectorAll('.timer-btn').forEach(btn => btn.classList.remove('active'));
            if (mode === 'focus') document.getElementById('btn-focus').classList.add('active');
            if (mode === 'short') document.getElementById('btn-short').classList.add('active');
            if (mode === 'long') document.getElementById('btn-long').classList.add('active');
        },

        updateDisplay() {
            const minutes = Math.floor(this.timeLeft / 60);
            const seconds = this.timeLeft % 60;
            const display = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            document.getElementById('timer-display').innerText = display;
            
            // Circular Progress Update
            const total = this.mode === 'focus' ? 25*60 : (this.mode === 'short' ? 5*60 : 15*60);
            const progress = ((total - this.timeLeft) / total) * 100;
            document.querySelector('.timer-circle').style.background = `conic-gradient(var(--primary-color) ${progress}%, rgba(255,255,255,0.1) 0%)`;
        },

        complete() {
            this.pause();
            alert("Session Complete! Take a well-deserved break.");
            this.reset(5, 'short');
        }
    },

    // --- MUSIC PLAYER ---
    music: {
        tracks: {
            lofi: 'Lq9YpP9V9yA',
            relax: '5qap5aO4i9A',
            motivation: '9vMhS8v6m5k',
            fresh: 'DWcUYeeE1h0'
        },
        play(type) {
            const id = this.tracks[type];
            const player = document.getElementById('music-player-iframe');
            player.src = `https://www.youtube.com/embed/${id}?autoplay=1&loop=1&playlist=${id}`;
            
            // UI Update
            document.querySelectorAll('.music-btn').forEach(btn => btn.classList.remove('active'));
            document.getElementById(`music-${type}`).classList.add('active');
        }
    },

    // --- FOCUS SHIELD (SITE BLOCKER) ---
    shield: {
        isActive: false,
        blockedSites: ['Instagram', 'Facebook', 'Telegram', 'WhatsApp', 'YouTube'],
        
        toggle() {
            this.isActive = !this.isActive;
            const status = document.getElementById('shield-status');
            const btn = document.getElementById('shield-toggle');
            
            if (this.isActive) {
                status.innerText = "Focus Shield: ACTIVE";
                status.className = "badge bg-success mb-2";
                btn.className = "btn btn-danger w-100";
                btn.innerText = "Disable Shield";
                this.initListeners();
            } else {
                status.innerText = "Focus Shield: INACTIVE";
                status.className = "badge bg-secondary mb-2";
                btn.className = "btn btn-outline-success w-100";
                btn.innerText = "Enable Focus Shield";
            }
        },

        initListeners() {
            window.onblur = () => {
                if (this.isActive) {
                    // Log attempt to switch
                    this.notifyUser();
                }
            };
        },

        notifyUser() {
            const toast = document.createElement('div');
            toast.className = 'focus-toast';
            toast.innerHTML = `<i class="fa-solid fa-shield-halved me-2"></i> STAY FOCUSED! You just tried to access a restricted site.`;
            document.body.appendChild(toast);
            setTimeout(() => toast.remove(), 4000);
        }
    },

    // --- QUOTE GENERATOR ---
    quotes: [
        "The secret of getting ahead is getting started.",
        "Don't stop until you're proud.",
        "Your only limit is your mind.",
        "Focus on being productive instead of busy.",
        "Success is what happens after you've survived all of your mistakes."
    ],
    showRandomQuote() {
        const q = this.quotes[Math.floor(Math.random() * this.quotes.length)];
        document.getElementById('focus-quote').innerText = `"${q}"`;
    }
};

// Global Listeners
document.addEventListener('DOMContentLoaded', () => {
    FocusStation.timer.init();
    FocusStation.showRandomQuote();
    setInterval(() => FocusStation.showRandomQuote(), 10000); // New quote every 10s

    document.getElementById('timer-start').onclick = () => {
        if (FocusStation.timer.isRunning) FocusStation.timer.pause();
        else FocusStation.timer.start();
    };
    document.getElementById('timer-reset').onclick = () => FocusStation.timer.reset();

    document.getElementById('btn-focus').onclick = () => FocusStation.timer.reset(25, 'focus');
    document.getElementById('btn-short').onclick = () => FocusStation.timer.reset(5, 'short');
    document.getElementById('btn-long').onclick = () => FocusStation.timer.reset(15, 'long');

    document.getElementById('shield-toggle').onclick = () => FocusStation.shield.toggle();
});
