document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('catalyst-form');
    const generateButton = document.getElementById('generate-button');
    const mainForm = document.getElementById('main-form');
    const loadingState = document.getElementById('loading-state');
    const resultDisplay = document.getElementById('result-display');
    const resultLink = document.getElementById('result-link');

    form.addEventListener('submit', async (event) => {
        event.preventDefault();

        const formData = new FormData(form);
        const data = {};
        formData.forEach((value, key) => { data[key] = value; });

        mainForm.classList.add('hidden');
        resultDisplay.classList.add('hidden');
        loadingState.classList.remove('hidden');
        generateButton.disabled = true;

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'An unknown error occurred.');
            }

            const result = await response.json();
            
            loadingState.classList.add('hidden');
            // MODIFIED LINE: Use the new sparkUrl and make it a relative link
            resultLink.href = result.sparkUrl; 
            resultDisplay.classList.remove('hidden');

            // Change the link text to be more accurate
            resultLink.textContent = "Click here to view your Spark Page";

        } catch (error) {
            loadingState.classList.add('hidden');
            mainForm.classList.remove('hidden');
            alert(`Error: ${error.message}`);
        } finally {
            generateButton.disabled = false;
        }
    });
});