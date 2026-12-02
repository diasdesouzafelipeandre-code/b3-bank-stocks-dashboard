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
    return Number(value).toLocaleString("pt-BR");
  }

  if (field === "lowest_in_3mo" || field === "highest_in_3mo") {
    return `R$ ${Number(value).toLocaleString("pt-BR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;
  }

  if (field === "total_variation_in_3mo") {
    const variation = Number(value).toLocaleString("pt-BR", {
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
  modalStatus.textContent = "Carregando informações...";
  modal.showModal();

  try {
    const response = await fetch(`/api/tickers/${encodeURIComponent(symbol)}`);
    const info = await response.json();
    if (!response.ok) {
      throw new Error(info.message || "Não foi possível consultar o ticker.");
    }

    for (const field of modalFields) {
      field.textContent = formatValue(field.dataset.field, info[field.dataset.field]);
    }
    modalStatus.hidden = true;
    modalDetails.hidden = false;
  } catch (error) {
    modalStatus.textContent = `Erro ao carregar informações: ${error.message}`;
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
