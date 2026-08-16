document.addEventListener('DOMContentLoaded', () => {
  const conditionBoxes = document.querySelectorAll('input[name="health_conditions"]');
  if (!conditionBoxes.length) return;

  const noneBox = Array.from(conditionBoxes).find((box) => box.value === 'none');
  if (!noneBox) return;

  conditionBoxes.forEach((box) => {
    box.addEventListener('change', () => {
      if (box === noneBox && box.checked) {
        // Selecting "None" clears every other condition.
        conditionBoxes.forEach((other) => {
          if (other !== noneBox) other.checked = false;
        });
      } else if (box !== noneBox && box.checked) {
        // Selecting any real condition clears "None".
        noneBox.checked = false;
      }
    });
  });
});
