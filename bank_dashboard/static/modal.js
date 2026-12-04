const modal = document.querySelector("#ticker-modal");
const modalTitle = document.querySelector("#modal-title");
const modalStatus = document.querySelector("#modal-status");
const modalDetails = document.querySelector("#modal-details");
const modalFields = document.querySelectorAll("[data-field]");

function formatValue(field, value) {
  if (value === "N/A" || value === null || value === undefined) {
    return "N/A";
  }

  if (field === "market_cap") {
    return Number(value).toLocaleString("en-US");
  }

  if (field === "lowest_in_period" || field === "highest_in_period") {
    return `R$ ${Number(value).toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;
  }

  if (field === "total_variation_in_period") {
    const variation = Number(value).toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    return `${variation}%`;
  }

  return value;
}

async function showTickerInfo(symbol) {
  modalTitle.textContent = symbol;
  modalDetails.hidden = true;
  modalStatus.hidden = false;
  modalStatus.textContent = "Loading information...";
  modal.showModal();

  try {
    const period = new URLSearchParams(window.location.search).get("period") || "3mo";
    const response = await fetch(
      `/api/tickers/${encodeURIComponent(symbol)}?period=${encodeURIComponent(period)}`,
    );
    const info = await response.json();
    if (!response.ok) {
      throw new Error(info.message || "Unable to retrieve ticker information.");
    }

    for (const field of modalFields) {
      field.textContent = formatValue(field.dataset.field, info[field.dataset.field]);
    }
    modalStatus.hidden = true;
    modalDetails.hidden = false;
  } catch (error) {
    modalStatus.textContent = `Error loading information: ${error.message}`;
  }
}

document.querySelectorAll(".ticker-card").forEach((card) => {
  card.addEventListener("click", () => showTickerInfo(card.dataset.ticker));
});

document.querySelector("#modal-close").addEventListener("click", () => modal.close());

modal.addEventListener("click", (event) => {
  if (event.target === modal) {
    modal.close();
  }
});
