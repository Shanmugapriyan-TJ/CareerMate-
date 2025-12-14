const API_URL = "http://localhost:8000";

document.addEventListener("DOMContentLoaded", () => {
    // Elements
    const setupView = document.getElementById("setupView");
    const questionView = document.getElementById("questionView");
    const completionView = document.getElementById("completionView");

    const roleInput = document.getElementById("roleInput");
    const experienceInput = document.getElementById("experienceInput");
    const startBtn = document.getElementById("startBtn");
    const setupError = document.getElementById("setupError");

    const currentQNumEl = document.getElementById("currentQNum");
    const totalQNumEl = document.getElementById("totalQNum");
    const questionTextEl = document.getElementById("questionText");
    const answerInput = document.getElementById("answerInput");
    const submitAnswerBtn = document.getElementById("submitAnswerBtn");
    const nextQuestionBtn = document.getElementById("nextQuestionBtn");

    const feedbackArea = document.getElementById("feedbackArea");
    const scoreBadge = document.getElementById("scoreBadge");
    const feedbackText = document.getElementById("feedbackText");
    const tipText = document.getElementById("tipText");

    // State
    let questions = [];
    let currentQuestionIndex = 0;

    // Start Interview
    startBtn.addEventListener("click", async () => {
        const role = roleInput.value.trim();
        const experience = experienceInput.value;

        if (!role) {
            setupError.textContent = "Please enter a target role.";
            setupError.classList.remove("hidden");
            return;
        }

        setupError.classList.add("hidden");
        startBtn.disabled = true;
        startBtn.innerHTML = '<span class="loader"></span> Generating...';

        try {
            const response = await fetch(`${API_URL}/api/interview/questions`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ role, experience_level: experience })
            });

            const data = await response.json();

            if (data.questions && data.questions.length > 0) {
                questions = data.questions;
                currentQuestionIndex = 0;
                showQuestionView();
            } else {
                throw new Error("No questions returned");
            }

        } catch (error) {
            console.error(error);
            setupError.textContent = "Failed to generate questions. Please try again.";
            setupError.classList.remove("hidden");
            startBtn.disabled = false;
            startBtn.textContent = "Start Interview";
        }
    });

    function showQuestionView() {
        setupView.classList.add("hidden");
        questionView.classList.remove("hidden");
        loadQuestion(0);
    }

    function loadQuestion(index) {
        currentQNumEl.textContent = index + 1;
        totalQNumEl.textContent = questions.length;
        questionTextEl.textContent = questions[index];
        answerInput.value = "";
        answerInput.disabled = false;

        // Reset UI state
        feedbackArea.classList.add("hidden");
        submitAnswerBtn.classList.remove("hidden");
        nextQuestionBtn.classList.add("hidden");
        answerInput.focus();
    }

    // Submit Answer
    submitAnswerBtn.addEventListener("click", async () => {
        const answer = answerInput.value.trim();
        if (!answer) {
            alert("Please provide an answer first.");
            return;
        }

        submitAnswerBtn.disabled = true;
        submitAnswerBtn.innerHTML = '<span class="loader"></span> Evaluating...';
        answerInput.disabled = true;

        try {
            const currentQuestion = questions[currentQuestionIndex];

            const response = await fetch(`${API_URL}/api/interview/evaluate`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question: currentQuestion, answer: answer })
            });

            const data = await response.json();
            showFeedback(data);

        } catch (error) {
            console.error(error);
            alert("Failed to evaluate answer.");
            submitAnswerBtn.disabled = false;
            submitAnswerBtn.textContent = "Submit Answer";
            answerInput.disabled = false;
        }
    });

    function showFeedback(data) {
        // Hide submit, show next
        submitAnswerBtn.classList.add("hidden");
        submitAnswerBtn.disabled = false; // Reset for next time
        submitAnswerBtn.textContent = "Submit Answer";

        nextQuestionBtn.classList.remove("hidden");

        // Populate feedback
        feedbackArea.classList.remove("hidden");

        const score = data.score || 0;
        scoreBadge.textContent = `Score: ${score}/100`;

        // Color code score
        scoreBadge.className = "score-badge";
        if (score >= 80) scoreBadge.classList.add("score-high");
        else if (score >= 60) scoreBadge.classList.add("score-med");
        else scoreBadge.classList.add("score-low");

        feedbackText.textContent = data.feedback || "No feedback available.";
        tipText.textContent = data.improvement_tip || "Keep practicing!";

        // Scroll to feedback
        feedbackArea.scrollIntoView({ behavior: "smooth" });
    }

    // Next Question
    nextQuestionBtn.addEventListener("click", () => {
        currentQuestionIndex++;
        if (currentQuestionIndex < questions.length) {
            loadQuestion(currentQuestionIndex);
        } else {
            showCompletionView();
        }
    });

    function showCompletionView() {
        questionView.classList.add("hidden");
        completionView.classList.remove("hidden");
    }
});
