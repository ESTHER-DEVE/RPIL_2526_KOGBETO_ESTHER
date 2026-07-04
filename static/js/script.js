document.getElementById("search-form").addEventListener("submit", async function (e) {
  e.preventDefault();

  const matieres = document.getElementById("matieres").value;
  const heure = document.getElementById("heure").value;
  const filiere = document.getElementById("filiere").value;

  const messageZone = document.getElementById("message-zone");
  const resultatsZone = document.getElementById("resultats");
  messageZone.innerHTML = "";
  resultatsZone.innerHTML = "";

  try {
    const response = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ matieres, heure, filiere }),
    });

    const data = await response.json();

    if (!response.ok) {
      messageZone.innerHTML = `<div class="alert alert-warning">${data.error}</div>`;
      return;
    }

    if (data.nombre === 0) {
      messageZone.innerHTML = `<div class="alert alert-info">Aucun mentor compatible trouvé. Essayez d'autres matières ou horaires.</div>`;
      return;
    }

    data.resultats.forEach((mentor) => {
      const col = document.createElement("div");
      col.className = "col-md-6";
      col.innerHTML = `
        <div class="card mentor-card shadow-sm h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-start">
              <h5 class="card-title">${mentor.nom}</h5>
              <span class="badge bg-success score-badge">${mentor.score}%</span>
            </div>
            <p class="card-text mb-1"><strong>Matières en commun :</strong> ${mentor.matieres_communes.join(", ")}</p>
            <p class="card-text mb-1"><strong>Disponibilités :</strong> ${mentor.disponibilites}</p>
            <p class="card-text mb-1"><strong>Créneau correspondant :</strong> ${mentor.creneau_correspondant}</p>
            <p class="card-text mb-1"><strong>Format :</strong> ${mentor.format_mentorat}</p>
            <p class="card-text mb-0"><strong>Filière :</strong> ${mentor.filiere || "-"}</p>
          </div>
        </div>`;
      resultatsZone.appendChild(col);
    });
  } catch (err) {
    messageZone.innerHTML = `<div class="alert alert-danger">Erreur de connexion au serveur.</div>`;
    console.error(err);
  }
});
