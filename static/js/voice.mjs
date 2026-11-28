// SnakeResQ AI - Multilingual Voice Assistance

function speakText(text, language = "en-IN") {

    if (!("speechSynthesis" in window)) {
        alert("Voice assistance is not supported by this browser.");
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = language;
    speech.rate = 0.85;
    speech.pitch = 1;
    speech.volume = 1;

    const voices = window.speechSynthesis.getVoices();

    const selectedVoice = voices.find(
        voice => voice.lang === language
    ) || voices.find(
        voice => voice.lang.startsWith(language.split("-")[0])
    );

    if (!selectedVoice) {
        alert("Voice for this language is unavailable. Please read the displayed instructions.");
        return;
    }

    speech.voice = selectedVoice;

    speech.onerror = function (event) {
        if (!["canceled", "interrupted"].includes(event.error)) {
            console.error("Speech error:", event.error);
            alert("Audio unavailable. Please read the instructions.");
        }
    };

    window.speechSynthesis.speak(speech);
}


// Stop the current voice instructions

function stopVoice() {

    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
    }
}


// Retrieve first aid from the Flask backend

async function speakFirstAid(language = "en") {

    try {

        const response = await fetch(
            `/api/first-aid?lang=${encodeURIComponent(language)}`
        );

        const result = await response.json();

        if (!response.ok || !result.ok) {
            throw new Error("First-aid content unavailable");
        }

        const data = result.data;

        const instructions = [
            data.emergency_message,
            language === "hi" ? "क्या करें।" : "What to do.",
            ...data.dos,
            language === "hi" ? "क्या न करें।" : "What not to do.",
            ...data.donts
        ].join(" ");

        speakText(instructions, data.language);

    } catch (error) {

        console.error("First-aid error:", error);

        alert(
            "Voice guidance unavailable. Do not delay emergency medical care."
        );
    }
}