
document.addEventListener("DOMContentLoaded", () => {
    const cartBox = document.querySelector(".two > .box");
    const totalElement = cartBox?.querySelector(".total span:last-child");
    const payButton = document.querySelector(".pay");

    if (!cartBox || !totalElement || !payButton) return;

    // Получаем цену одного товара
    function getPrice(item) {
        const priceElement = item.querySelector(":scope > b");
        return Number(priceElement.textContent.replace(/\D/g, ""));
    }

    // Пересчитываем общую сумму
    function updateTotal() {
        const items = cartBox.querySelectorAll(".ci");

        const total = [...items].reduce((sum, item) => {
            return sum + getPrice(item);
        }, 0);

        const formattedTotal =
            new Intl.NumberFormat("ru-RU").format(total) + " ₽";

        totalElement.textContent = formattedTotal;
        payButton.textContent = `Оплатить ${formattedTotal}`;

        if (items.length === 0) {
            const message = document.createElement("p");
            message.textContent = "Корзина пуста";
            message.className = "cart-empty";

            cartBox.insertBefore(
                message,
                cartBox.querySelector(".total")
            );

            payButton.disabled = true;
        }
    }

    // Добавляем кнопки удаления
    const items = cartBox.querySelectorAll(".ci");

    items.forEach(item => {
        const details = item.children[1];

        const removeButton = document.createElement("button");
        removeButton.type = "button";
        removeButton.textContent = "Удалить";
        removeButton.className = "remove-item";

        removeButton.addEventListener("click", () => {
            item.remove();
            updateTotal();
        });

        details.appendChild(removeButton);
    });

    updateTotal();
});
