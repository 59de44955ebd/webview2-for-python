window.addEventListener("DOMContentLoaded", () => {
	let greetInputEl = document.querySelector("#greet-input");
	document.querySelector("#greet-form").addEventListener("submit", (e) => {
		e.preventDefault();
		if (greetInputEl.value)
			new Notification(`Hi ${greetInputEl.value}, nice to meet you!`);
	});
});
