document.addEventListener('DOMContentLoaded', () => {
    // Find all textareas on the page
    const textareas = document.querySelectorAll('textarea');

    textareas.forEach((textarea, index) => {
        // Skip if it already has a dictation button or is disabled/readonly
        if (textarea.disabled || textarea.readOnly || textarea.dataset.dictationAttached) {
            return;
        }

        // Mark as attached
        textarea.dataset.dictationAttached = "true";

        // Create a wrapper for positioning
        const wrapper = document.createElement('div');
        wrapper.style.position = 'relative';
        wrapper.style.display = 'block';
        wrapper.style.width = '100%';
        
        // Insert wrapper before textarea, then move textarea inside it
        textarea.parentNode.insertBefore(wrapper, textarea);
        wrapper.appendChild(textarea);

        // Create the Mic Button
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'btn btn-sm btn-outline-primary rounded-circle shadow-sm';
        button.innerHTML = '<i class="fa-solid fa-microphone"></i>';
        button.title = "Dictate (Voice to Text)";
        
        // Position it floating at the top-right corner of the textarea
        button.style.position = 'absolute';
        button.style.top = '10px';
        button.style.right = '10px';
        button.style.zIndex = '10';
        button.style.width = '35px';
        button.style.height = '35px';
        button.style.display = 'flex';
        button.style.alignItems = 'center';
        button.style.justifyContent = 'center';
        button.style.transition = 'all 0.3s ease';

        wrapper.appendChild(button);

        // Attach recording logic
        let isRecording = false;
        let mediaRecorder;
        let audioChunks = [];

        button.addEventListener('click', async (e) => {
            e.preventDefault();
            
            if (!isRecording) {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    mediaRecorder = new MediaRecorder(stream);
                    
                    mediaRecorder.ondataavailable = (event) => {
                        audioChunks.push(event.data);
                    };
                    
                    mediaRecorder.onstop = async () => {
                        button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
                        button.classList.remove('btn-danger');
                        button.classList.add('btn-secondary');
                        
                        const audioBlob = new Blob(audioChunks);
                        audioChunks = [];
                        
                        // Convert to WAV
                        try {
                            const wavBlob = await convertToWav(audioBlob);
                            
                            // Send to backend
                            const formData = new FormData();
                            formData.append('audio', wavBlob, 'recording.wav');
                            
                            const response = await fetch('/api/transcribe/', {
                                method: 'POST',
                                body: formData
                            });
                            
                            const result = await response.json();
                            
                            if (response.ok && result.text) {
                                const currentText = textarea.value;
                                textarea.value = currentText + (currentText && !currentText.endsWith(' ') ? ' ' : '') + result.text;
                                // Trigger input event to notify any JS listeners (like auto-resize)
                                textarea.dispatchEvent(new Event('input', { bubbles: true }));
                            } else {
                                console.error('Transcription failed:', result.error);
                            }
                        } catch (err) {
                            console.error('Error in transcription pipeline:', err);
                        }
                        
                        // Reset button
                        button.innerHTML = '<i class="fa-solid fa-microphone"></i>';
                        button.classList.remove('btn-secondary');
                        button.classList.add('btn-outline-primary');
                        button.title = "Dictate (Voice to Text)";
                    };
                    
                    mediaRecorder.start();
                    isRecording = true;
                    
                    button.innerHTML = '<i class="fa-solid fa-stop"></i>';
                    button.classList.remove('btn-outline-primary');
                    button.classList.add('btn-danger');
                    button.title = "Stop Recording";
                    
                } catch (err) {
                    console.error("Microphone access denied or not available: " + err);
                    alert("Please allow microphone access to use dictation.");
                }
            } else {
                mediaRecorder.stop();
                isRecording = false;
                // Stop all tracks to release mic
                mediaRecorder.stream.getTracks().forEach(track => track.stop());
            }
        });
    });
});

// Helper function to convert Blob to 16kHz Mono WAV
async function convertToWav(blob) {
    const arrayBuffer = await blob.arrayBuffer();
    const audioContext = new (window.AudioContext || window.webkitAudioContext)({sampleRate: 16000});
    const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
    
    const numOfChan = audioBuffer.numberOfChannels;
    const length = audioBuffer.length * numOfChan * 2 + 44;
    const buffer = new ArrayBuffer(length);
    const view = new DataView(buffer);
    const channels = [];
    let sample;
    let offset = 0;
    let pos = 0;

    // write WAVE header
    setUint32(0x46464952); // "RIFF"
    setUint32(length - 8); // file length - 8
    setUint32(0x45564157); // "WAVE"
    setUint32(0x20746d66); // "fmt " chunk
    setUint32(16); // length = 16
    setUint16(1); // PCM (uncompressed)
    setUint16(1); // mono (force 1 channel for whisper)
    setUint32(16000); // sample rate
    setUint32(16000 * 2); // byte rate (sample rate * block align)
    setUint16(2); // block align (1 channel * 2 bytes)
    setUint16(16); // bits per sample

    setUint32(0x61746164); // "data" chunk
    setUint32(length - pos - 4); // chunk length

    // write interleaved data (force mono by averaging if stereo)
    for (let i = 0; i < audioBuffer.numberOfChannels; i++) {
        channels.push(audioBuffer.getChannelData(i));
    }

    while (pos < length) {
        for (let i = 0; i < numOfChan; i++) {
            // interleave channels if more than 1, otherwise just 1
            sample = Math.max(-1, Math.min(1, channels[i][offset])); // clamp
            sample = (0.5 + sample < 0 ? sample * 32768 : sample * 32767) | 0; // scale to 16-bit integer
            view.setInt16(pos, sample, true);
            pos += 2;
        }
        offset++;
    }

    function setUint16(data) {
        view.setUint16(pos, data, true);
        pos += 2;
    }

    function setUint32(data) {
        view.setUint32(pos, data, true);
        pos += 4;
    }

    return new Blob([buffer], { type: "audio/wav" });
}
