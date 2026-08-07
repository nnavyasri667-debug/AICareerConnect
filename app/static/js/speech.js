/**
 * speech.js — Browser Speech API Helpers
 * =========================================
 * Provides client-side Speech-to-Text (via Web Speech API)
 * and Text-to-Speech (via SpeechSynthesis API) with fallback
 * to the server-side endpoints.
 */

(function () {
    'use strict';

    const SpeechHelper = {
        isRecording: false,
        recognition: null,
        lastResponse: '',

        /**
         * Initialize the speech recognition engine.
         */
        init() {
            const micBtn = document.getElementById('mic-btn');
            if (!micBtn) return;

            micBtn.addEventListener('click', () => this.toggleRecording());

            // Check browser support
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                micBtn.title = 'Speech recognition not supported in this browser';
                micBtn.style.opacity = '0.5';
                console.warn('Web Speech API not supported');
                return;
            }

            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';

            this.recognition.onresult = (event) => this._onResult(event);
            this.recognition.onend = () => this._onEnd();
            this.recognition.onerror = (event) => this._onError(event);
        },

        /**
         * Toggle voice recording on/off.
         */
        toggleRecording() {
            if (this.isRecording) {
                this.stopRecording();
            } else {
                this.startRecording();
            }
        },

        /**
         * Start voice recording.
         */
        startRecording() {
            if (!this.recognition) {
                this._fallbackRecording();
                return;
            }

            this.isRecording = true;
            const micBtn = document.getElementById('mic-btn');
            const status = document.getElementById('input-status');

            micBtn.classList.add('recording');
            micBtn.textContent = '⏹';
            if (status) status.textContent = '🎤 Listening... Speak now';

            try {
                this.recognition.start();
            } catch (e) {
                console.error('Speech recognition start failed:', e);
                this._resetMic();
            }
        },

        /**
         * Stop voice recording.
         */
        stopRecording() {
            this.isRecording = false;
            if (this.recognition) {
                this.recognition.stop();
            }
            this._resetMic();
        },

        /**
         * Handle speech recognition results.
         */
        _onResult(event) {
            const input = document.getElementById('message-input');
            if (!input) return;

            let transcript = '';
            for (let i = event.resultIndex; i < event.results.length; i++) {
                transcript += event.results[i][0].transcript;
            }

            input.value = transcript;

            // If the result is final, auto-send
            const lastResult = event.results[event.results.length - 1];
            if (lastResult.isFinal) {
                this.stopRecording();
                // Trigger send via chat.js
                if (window.ChatApp && window.ChatApp.sendMessage) {
                    window.ChatApp.sendMessage('speech');
                }
            }
        },

        /**
         * Handle recognition end.
         */
        _onEnd() {
            this._resetMic();
        },

        /**
         * Handle recognition errors.
         */
        _onError(event) {
            console.error('Speech recognition error:', event.error);
            const status = document.getElementById('input-status');

            switch (event.error) {
                case 'no-speech':
                    if (status) status.textContent = 'No speech detected. Try again.';
                    break;
                case 'not-allowed':
                    if (status) status.textContent = 'Microphone access denied. Please allow microphone.';
                    break;
                default:
                    if (status) status.textContent = `Speech error: ${event.error}`;
            }

            this._resetMic();
            setTimeout(() => { if (status) status.textContent = ''; }, 3000);
        },

        /**
         * Reset the mic button to its default state.
         */
        _resetMic() {
            this.isRecording = false;
            const micBtn = document.getElementById('mic-btn');
            const status = document.getElementById('input-status');

            if (micBtn) {
                micBtn.classList.remove('recording');
                micBtn.textContent = '🎤';
            }
            if (status && status.textContent.startsWith('🎤')) {
                status.textContent = '';
            }
        },

        /**
         * Fallback: use the server-side STT endpoint with MediaRecorder.
         */
        async _fallbackRecording() {
            const status = document.getElementById('input-status');
            if (status) status.textContent = 'Using server-side speech recognition...';

            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                const mediaRecorder = new MediaRecorder(stream);
                const chunks = [];

                mediaRecorder.ondataavailable = (e) => chunks.push(e.data);

                mediaRecorder.onstop = async () => {
                    stream.getTracks().forEach(t => t.stop());
                    const blob = new Blob(chunks, { type: 'audio/webm' });
                    const formData = new FormData();
                    formData.append('audio', blob, 'recording.webm');

                    try {
                        const response = await fetch('/speech/api/stt', { method: 'POST', body: formData });
                        const data = await response.json();
                        if (data.text) {
                            document.getElementById('message-input').value = data.text;
                        }
                    } catch (err) {
                        console.error('Server STT failed:', err);
                    }

                    this._resetMic();
                    if (status) status.textContent = '';
                };

                mediaRecorder.start();
                this.isRecording = true;
                const micBtn = document.getElementById('mic-btn');
                micBtn.classList.add('recording');
                micBtn.textContent = '⏹';

                // Auto-stop after 10 seconds
                setTimeout(() => {
                    if (mediaRecorder.state === 'recording') {
                        mediaRecorder.stop();
                    }
                }, 10000);

                // Stop on click
                micBtn.addEventListener('click', () => {
                    if (mediaRecorder.state === 'recording') {
                        mediaRecorder.stop();
                    }
                }, { once: true });

            } catch (err) {
                console.error('Microphone access failed:', err);
                if (status) status.textContent = 'Microphone access denied.';
                this._resetMic();
            }
        },

        /**
         * Speak text aloud using the browser's SpeechSynthesis API.
         * Falls back to server-side TTS if unavailable.
         */
        speak(text) {
            if (!text) return;

            // Try browser SpeechSynthesis first
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel(); // Stop any ongoing speech
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.rate = 1.0;
                utterance.pitch = 1.0;
                utterance.lang = 'en-US';
                window.speechSynthesis.speak(utterance);
                return;
            }

            // Fallback to server-side TTS
            this._serverTTS(text);
        },

        /**
         * Use the server-side TTS endpoint.
         */
        async _serverTTS(text) {
            try {
                const response = await fetch('/speech/api/tts', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text }),
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = URL.createObjectURL(blob);
                    const audio = new Audio(url);
                    audio.play();
                    audio.onended = () => URL.revokeObjectURL(url);
                }
            } catch (error) {
                console.error('Server TTS failed:', error);
            }
        }
    };

    // Initialize on DOM ready
    document.addEventListener('DOMContentLoaded', () => SpeechHelper.init());

    // Expose globally for chat.js
    window.SpeechHelper = SpeechHelper;
})();
