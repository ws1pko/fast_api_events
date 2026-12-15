document.addEventListener("DOMContentLoaded", () => {
    const filters = document.querySelector(".filters");
    const cards = document.querySelectorAll(".grid .ev");

    if (!filters || !cards.length) return;

    const categoryMap = {
        "все": null,
        "концерты": "концерт",
        "театр": "театр",
        "фестивали": "фестиваль",
        "выставки": "выставка"
    };

    const buttons = filters.querySelectorAll("span");

    buttons.forEach(button => {
        button.addEventListener("click", () => {
            const selectedCategory = categoryMap[
                button.textContent.trim().toLowerCase()
            ];

            // Подсветка выбранного фильтра
            buttons.forEach(item => item.classList.remove("on"));
            button.classList.add("on");

            // Фильтрация карточек
            cards.forEach(card => {
                const category = card
                    .querySelector(".img")
                    .textContent
                    .trim()
                    .toLowerCase();

                const matches = (
                    selectedCategory === null ||
                    category === selectedCategory
                );

                card.hidden = !matches;
            });
        });
    });
});
