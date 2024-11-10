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
document.addEventListener('DOMContentLoaded', function() {
    // Select the custom checkbox div and the hidden input
    const customCheckbox = document.querySelector('.ms-checkbox');
    const hiddenInput = document.getElementById('Terms-Two-2');
  
    // Add click event listener to the custom checkbox div
    customCheckbox.addEventListener('click', function() {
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


