const form = document.getElementById("predictionForm");
const button = document.getElementById("predictBtn");

form.addEventListener("submit", function () {

    button.disabled = true;

    button.innerHTML = "⏳ Predicting...";

});