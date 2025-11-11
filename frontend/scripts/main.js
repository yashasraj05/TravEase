import ApiService from "../services/apiService.js";

const travelList = document.getElementById("travelList");
const addTravelBtn = document.getElementById("addTravelBtn");
const modal = document.getElementById("travelModal");
const closeModalBtn = document.getElementById("closeModalBtn");
const travelForm = document.getElementById("travelForm");
const modalTitle = document.getElementById("modalTitle");

// ✅ Delete confirmation modal
const confirmModal = document.getElementById("confirmModal");
const cancelDeleteBtn = document.getElementById("cancelDeleteBtn");
const confirmDeleteBtn = document.getElementById("confirmDeleteBtn");

let editTravelId = "";
let deleteTravelId = "";

document.addEventListener("DOMContentLoaded", () => {
  loadTravels();
});

async function loadTravels() {
  try {
    const travels = await ApiService.get("/travel/");
    renderTravels(travels);
  } catch (error) {
    console.error("Error fetching travel combos:", error);
    travelList.innerHTML = `<p class="error-text">Failed to load combos.</p>`;
  }
}

function renderTravels(travels = []) {
  if (!travels.length) {
    travelList.innerHTML = `<p>No travel combos found. Add one!</p>`;
    return;
  }

  travelList.innerHTML = travels
    .map(
      (t) => `
        <div class="travel-card">
          <div class="travel-info">
            <h3>${escapeHtml(t.title)}</h3>
            <p><strong>Category:</strong> ${escapeHtml(t.category)}</p>
            <p><strong>Price:</strong> ₹${t.base_price}</p>
            <p><strong>Inclusions:</strong> ${escapeHtml(t.inclusions)}</p>
            <p><strong>Description:</strong> ${escapeHtml(t.description)}</p>
            <p><strong>Created At:</strong> ${
              t.created_at ? new Date(t.created_at).toLocaleString() : "-"
            }</p>
          </div>
          <div class="travel-actions">
            <button
              class="btn-edit"
              data-action="edit"
              data-id="${t.id}"
              data-title="${escapeAttr(t.title)}"
              data-description="${escapeAttr(t.description)}"
              data-category="${escapeAttr(t.category)}"
              data-base_price="${t.base_price}"
              data-inclusions="${escapeAttr(t.inclusions)}"
            >
              <i class="fa-solid fa-pen"></i>
            </button>
            <button class="btn-delete" data-action="delete" data-id="${t.id}">
              <i class="fa-solid fa-trash"></i>
            </button>
          </div>
        </div>
      `
    )
    .join("");
}

// Modal Handling
addTravelBtn.addEventListener("click", () => openModal());
closeModalBtn.addEventListener("click", () => closeModal());

function openModal(travel = null) {
  modal.style.display = "flex";
  if (travel) {
    modalTitle.textContent = "Edit Travel Combo";
    document.getElementById("title").value = travel.title || "";
    document.getElementById("description").value = travel.description || "";
    document.getElementById("category").value = travel.category || "";
    document.getElementById("base_price").value = travel.base_price || "";
    document.getElementById("inclusions").value = travel.inclusions || "";
  } else {
    modalTitle.textContent = "Add Travel Combo";
    travelForm.reset();
  }
}

function closeModal() {
  modal.style.display = "none";
  editTravelId = null;
}

// Handle form submission
travelForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const travelData = {
    id: editTravelId || new Date().getTime().toString(),
    title: travelForm.title.value,
    description: travelForm.description.value,
    category: travelForm.category.value,
    base_price: parseFloat(travelForm.base_price.value),
    inclusions: travelForm.inclusions.value,
    created_at: new Date().toISOString(),
  };

  try {
    if (editTravelId) {
      await ApiService.put(`/travel/${editTravelId}`, travelData);
    } else {
      await ApiService.post("/travel/", travelData);
    }
    closeModal();
    loadTravels();
  } catch (error) {
    console.error("Error saving travel combo:", error);
  }
});

// Edit Travel
async function editTravel(id, data) {
  editTravelId = id;
  openModal(data);
}

// ✅ Delete Travel using custom modal
function showDeleteModal(id) {
  deleteTravelId = id;
  confirmModal.style.display = "flex";
}

async function handleDeleteConfirm() {
  if (!deleteTravelId) return;
  try {
    await ApiService.delete(`/travel/${deleteTravelId}`);
    confirmModal.style.display = "none";
    deleteTravelId = "";
    loadTravels();
  } catch (error) {
    console.error("Error deleting combo:", error);
  }
}

// Event Listeners for delete modal
cancelDeleteBtn.addEventListener("click", () => {
  confirmModal.style.display = "none";
  deleteTravelId = "";
});
confirmDeleteBtn.addEventListener("click", handleDeleteConfirm);

// Handle button clicks
travelList.addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-action]");
  if (!btn) return;
  const action = btn.dataset.action;
  const id = btn.dataset.id;

  if (action === "edit") {
    const data = {
      title: btn.dataset.title,
      description: btn.dataset.description,
      category: btn.dataset.category,
      base_price: btn.dataset.base_price,
      inclusions: btn.dataset.inclusions,
    };
    editTravel(id, data);
  } else if (action === "delete") {
    showDeleteModal(id);
  }
});

window.onclick = function (event) {
  if (event.target === modal) closeModal();
  if (event.target === confirmModal) confirmModal.style.display = "none";
};

function escapeHtml(str = "") {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function escapeAttr(str = "") {
  return String(str).replaceAll('"', "&quot;");
}
