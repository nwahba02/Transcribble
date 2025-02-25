//Script for Dropdown Menu
document.addEventListener('DOMContentLoaded', () => {
  const dropdownToggles = document.querySelectorAll('.w-dropdown-toggle');

  dropdownToggles.forEach(toggle => {
    toggle.addEventListener('click', (event) => {
      const dropdownList = toggle.nextElementSibling; // The corresponding .w-dropdown-list
      dropdownList.classList.toggle('show');
    });

    // Optional: Close the dropdown when clicking outside
    document.addEventListener('click', (event) => {
      if (!toggle.contains(event.target) && !toggle.nextElementSibling.contains(event.target)) {
        toggle.nextElementSibling.classList.remove('show');
      }
    });
  });
});


//Script for clicking checkbox
document.addEventListener('DOMContentLoaded', function () {
  // Select the custom checkbox div and the hidden input
  const customCheckbox = document.querySelector('.ms-checkbox');
  const hiddenInput = document.getElementById('Terms-Two-2');

  // Add click event listener to the custom checkbox div
  customCheckbox.addEventListener('click', function () {
    // Toggle the checked state of the hidden input
    hiddenInput.checked = !hiddenInput.checked;

    // Update the visual state based on the checked property
    if (hiddenInput.checked) {
      customCheckbox.classList.add('checked');
    } else {
      customCheckbox.classList.remove('checked');
    }
  });
});


document.addEventListener("DOMContentLoaded", function () {
  // 1. FAQ Toggle Functionality
  const faqAccordions = document.querySelectorAll(".combine-faq1_accordion");

  faqAccordions.forEach((accordion) => {
    const question = accordion.querySelector(".combine-faq1_question");
    const answer = accordion.querySelector(".combine-faq1_answer");

    // Ensure FAQ sections start open
    accordion.classList.add("active");
    answer.style.display = "block";

    question.addEventListener("click", function () {
      // Toggle active class
      accordion.classList.toggle("active");

      // Show/hide the answer section
      if (accordion.classList.contains("active")) {
        answer.style.display = "block";
      } else {
        answer.style.display = "none";
      }
    });
  });

  // 2. Slider Functionality
  const sliders = document.querySelectorAll(".w-slider");

  sliders.forEach((slider) => {
    const slides = slider.querySelectorAll(".w-slide");
    const nextButton = slider.querySelector(".w-slider-arrow-right");
    const prevButton = slider.querySelector(".w-slider-arrow-left");
    const navDots = slider.querySelectorAll(".w-slider-nav div");
    let currentSlideIndex = 0;

    function updateArrowVisibility() {
      // Hide left arrow on the first slide
      if (currentSlideIndex === 0) {
        prevButton.style.display = "none";
      } else {
        prevButton.style.display = "block";
      }

      // Hide right arrow on the last slide
      if (currentSlideIndex === slides.length - 1) {
        nextButton.style.display = "none";
      } else {
        nextButton.style.display = "block";
      }
    }

    function showSlide(index) {
      slides.forEach((slide, idx) => {
        slide.style.display = idx === index ? "block" : "none";
      });

      // Highlight active dot
      navDots.forEach((dot, idx) => {
        dot.classList.toggle("active", idx === index);
      });

      // Update arrows visibility based on current slide
      updateArrowVisibility();
    }

    // Initialize slider
    showSlide(currentSlideIndex);

    // Next Button
    nextButton.addEventListener("click", function () {
      if (currentSlideIndex < slides.length - 1) {
        currentSlideIndex++;
        showSlide(currentSlideIndex);
      }
    });

    document.addEventListener("DOMContentLoaded", function () {
      // 1. FAQ Toggle Functionality
      const faqAccordions = document.querySelectorAll(".combine-faq1_accordion");
    
      faqAccordions.forEach((accordion) => {
        const question = accordion.querySelector(".combine-faq1_question");
        const answer = accordion.querySelector(".combine-faq1_answer");
    
        // Append a span for the + and - sign
        const icon = document.createElement("span");
        icon.classList.add("faq-toggle-icon");
        icon.textContent = "+"; // Default state
        question.prepend(icon);
    
        question.addEventListener("click", function () {
          // Toggle active class
          accordion.classList.toggle("active");
    
          // Show/hide the answer section
          if (accordion.classList.contains("active")) {
            answer.style.display = "block";
            icon.textContent = "-"; // Change to "-" when expanded
          } else {
            answer.style.display = "none";
            icon.textContent = "+"; // Change back to "+"
          }
        });
      });
    });    

    // Previous Button
    prevButton.addEventListener("click", function () {
      if (currentSlideIndex > 0) {
        currentSlideIndex--;
        showSlide(currentSlideIndex);
      }
    });

    // Dot Navigation
    navDots.forEach((dot, idx) => {
      dot.addEventListener("click", function () {
        currentSlideIndex = idx;
        showSlide(currentSlideIndex);
      });
    });
  });
});

function fetchWords() {
  let genre = document.getElementById("genre").value;
  let difficulty = document.getElementById("difficulty").value;
  
  if (!genre || !difficulty) {
      alert("Please select both genre and difficulty!");
      return;
  }
  
  fetch(`/generate_words?genre=${genre}&difficulty=${difficulty}`)
      .then(response => response.json())
      .then(data => {
          // Display words in the corresponding labels
          let words = data.words;
          for (let i = 0; i < 8; i++) {
              let label = document.querySelectorAll(".checkbox_row label")[i];
              if (i < words.length) {
                  label.textContent = words[i];
              } else {
                  label.textContent = `Word ${i + 1}`;
              }
          }
      })
      .catch(error => {
          console.error("Error fetching words:", error);
      });
}
