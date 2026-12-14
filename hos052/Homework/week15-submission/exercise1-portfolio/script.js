// Get the button and the message paragraph from the page
const greetBtn = document.getElementById("greetBtn");
const greetMsg = document.getElementById("greetMsg");

// When the button is clicked, show a greeting message
greetBtn.addEventListener("click", function () {
  greetMsg.textContent = "Hello! Welcome to my portfolio website running inside Docker!";
});