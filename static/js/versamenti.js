// Pagina Versamenti: più righe sullo stesso F24.
(function () {
  "use strict";
  var corpo = document.getElementById("righe-corpo");
  if (!corpo) return;

  document.getElementById("aggiungi-riga").addEventListener("click", function () {
    var totale = document.getElementById("id_righe-TOTAL_FORMS");
    var indice = parseInt(totale.value, 10);
    var precedente = corpo.querySelector("tr:not([hidden]):last-child [name$='-anno_riferimento']");
    var html = document.getElementById("riga-vuota").innerHTML.replace(/__prefix__/g, String(indice));
    corpo.insertAdjacentHTML("beforeend", html.trim());
    totale.value = String(indice + 1);
    var riga = corpo.lastElementChild;
    // Di solito le righe dello stesso F24 sono dello stesso anno.
    if (precedente && precedente.value) riga.querySelector("[name$='-anno_riferimento']").value = precedente.value;
    riga.querySelector("select[name$='-tipo']").focus();
  });

  corpo.addEventListener("click", function (evento) {
    var pulsante = evento.target.closest(".elimina-riga");
    if (!pulsante || !window.confirm("Eliminare questa riga?")) return;
    var tr = pulsante.closest("tr");
    var cancella = tr.querySelector("input[name$='-DELETE']");
    if (cancella) cancella.checked = true;
    tr.hidden = true;
  });
})();
