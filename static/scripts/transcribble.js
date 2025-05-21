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
document.addEventListener("DOMContentLoaded", function () {
  console.log("Transcribble.js loaded successfully!"); // Debugging

  const checkWordsBtn = document.getElementById("checkWordsBtn");
  const storyInput = document.getElementById("storyInput");
  const wordCountDisplay = document.getElementById("wordCountDisplay");

  if (!checkWordsBtn || !storyInput || !wordCountDisplay) {
    console.error("Error: One or more elements are missing. Check IDs in step3.html.");
    return;
  }

  console.log("Check button found. Attaching event listener...");

  checkWordsBtn.addEventListener("click", function () {
    const storyText = storyInput.value.trim();
    const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

    console.log("✅ Sending story to backend:", storyText);

    fetch('/check-words', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken
      },
      body: JSON.stringify({ story: storyText })
    })
      .then(response => {
        if (!response.ok) throw new Error(`Server returned ${response.status}`);
        return response.json();
      })
      .then(data => {
        console.log("✅ Server Response:", data);

        // Update word count display
        wordCountDisplay.innerText = `Words Used: ${data.words_used}/${data.total_words}`;

        // Highlight used words
        const usedWords = data.used_words.map(word => word.toLowerCase());
        const wordElements = document.querySelectorAll('.word-container p');

        wordElements.forEach(el => {
          const wordText = el.textContent.trim().toLowerCase();
          if (usedWords.includes(wordText)) {
            el.classList.add('highlight-blue');
          } else {
            el.classList.remove('highlight-blue');
          }
        });
      })
      .catch(error => {
        console.error('❌ Error reaching backend:', error);
      });
  });
});


document.getElementById("publishStoryBtn").addEventListener("click", function(event) {
  const storyText = document.getElementById("storyInput").value.trim();
  const minCharLimit = 500;

  if (storyText.length < minCharLimit) {
      alert(`Your story must be at least ${minCharLimit} characters long.`);
      event.preventDefault(); // Stop form submission
  }
});


function toggleReplies(button) {
    const repliesDiv = button.nextElementSibling;
    const isHidden = repliesDiv.style.display === "none";
    repliesDiv.style.display = isHidden ? "block" : "none";

    if (isHidden) {
        button.textContent = "Hide Replies";
    } else {
        const count = repliesDiv.querySelectorAll('.reply-card').length;
        button.textContent = `Show Replies (${count})`;
    }
}

function startEdit(id) {
    document.getElementById(`comment-text-${id}`).style.display = 'none';
    document.getElementById(`edit-form-${id}`).style.display = 'block';
    document.getElementById(`edit-btn-${id}`).style.display = 'none'; // hide the Edit button
}

function cancelEdit(id) {
    document.getElementById(`edit-form-${id}`).style.display = 'none';
    document.getElementById(`comment-text-${id}`).style.display = 'block';
    document.getElementById(`edit-btn-${id}`).style.display = 'inline-block'; // show the Edit button again
}


function scrollToSection(sectionId) {
  const section = document.getElementById(sectionId);
  if (section) {
    const yOffset = 100; // scroll 20px more down from the top of the section
    const y = section.getBoundingClientRect().top + window.pageYOffset + yOffset;

    window.scrollTo({ top: y, behavior: 'smooth' });
  }
}
