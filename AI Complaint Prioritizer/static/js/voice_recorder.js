/**
 * AI Complaint Prioritizer - Voice Complaint & Speech-to-Text Controller
 */

class VoiceRecorder {
  constructor() {
    this.micBtn = document.getElementById('mic-btn');
    this.voiceBox = document.getElementById('voice-box');
    this.transcriptBox = document.getElementById('transcript-preview');
    this.transcriptInput = document.getElementById('voice_transcript_input');
    this.descInput = document.getElementById('description_input');
    this.audioWave = document.getElementById('audio-wave');
    this.voiceStatus = document.getElementById('voice-status');

    this.isRecording = false;
    this.recognition = null;
    this.mediaRecorder = null;
    this.audioChunks = [];

    this.initSpeechRecognition();
    this.bindEvents();
  }

  initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      this.recognition = new SpeechRecognition();
      this.recognition.continuous = true;
      this.recognition.interimResults = true;
      this.recognition.lang = 'en-US';

      this.recognition.onstart = () => {
        this.isRecording = true;
        this.updateUI(true);
        if (this.voiceStatus) this.voiceStatus.textContent = 'Listening... Speak your complaint clearly.';
      };

      this.recognition.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          } else {
            interimTranscript += event.results[i][0].transcript;
          }
        }

        const currentText = finalTranscript || interimTranscript;
        if (currentText) {
          if (this.transcriptBox) {
            this.transcriptBox.innerHTML = `<strong>"</strong>${currentText}<strong>"</strong>`;
          }
          if (this.transcriptInput) {
            this.transcriptInput.value = currentText;
          }
          if (this.descInput && (!this.descInput.value || this.descInput.value.length < 5)) {
            this.descInput.value = currentText;
          }

          // Trigger live AI analysis
          if (window.triggerLiveAIAnalysis) {
            window.triggerLiveAIAnalysis(currentText);
          }
        }
      };

      this.recognition.onerror = (event) => {
        console.warn('Speech recognition error:', event.error);
        if (this.voiceStatus) this.voiceStatus.textContent = `Speech error: ${event.error}. You can type or retry.`;
        this.stopRecording();
      };

      this.recognition.onend = () => {
        if (this.isRecording) {
          this.stopRecording();
        }
      };
    } else {
      if (this.voiceStatus) {
        this.voiceStatus.textContent = 'Browser speech recognition not supported. You can record audio directly or type.';
      }
    }
  }

  bindEvents() {
    if (this.micBtn) {
      this.micBtn.addEventListener('click', (e) => {
        e.preventDefault();
        this.toggleRecording();
      });
    }
  }

  toggleRecording() {
    if (this.isRecording) {
      this.stopRecording();
    } else {
      this.startRecording();
    }
  }

  startRecording() {
    if (this.recognition) {
      try {
        this.recognition.start();
      } catch (err) {
        console.error('Recognition start error:', err);
      }
    } else {
      // Fallback direct recording prompt
      showToast('Speech recognition not supported in this browser. Please type your complaint.', 'warning');
    }
  }

  stopRecording() {
    this.isRecording = false;
    this.updateUI(false);
    if (this.recognition) {
      try {
        this.recognition.stop();
      } catch (e) {}
    }
    if (this.voiceStatus) {
      this.voiceStatus.textContent = 'Recording stopped. Voice converted to text and analyzed.';
    }
    showToast('Voice processed & AI analysis updated!', 'success');
  }

  updateUI(recording) {
    if (this.micBtn) {
      this.micBtn.classList.toggle('active', recording);
    }
    if (this.voiceBox) {
      this.voiceBox.classList.toggle('recording', recording);
    }
    if (this.audioWave) {
      this.audioWave.style.display = recording ? 'flex' : 'none';
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('mic-btn')) {
    window.voiceRecorder = new VoiceRecorder();
  }
});
