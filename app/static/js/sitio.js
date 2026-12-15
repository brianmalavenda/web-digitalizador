// Pone el nombre de la columna en cada celda de las tablas .stack, para leerlas apiladas en el celular.
{
  const etiquetar = () => {
    for (const c of document.querySelectorAll('.stack td:not([data-l])')) {
      let i = 0, p = c;
      while ((p = p.previousElementSibling)) i += p.colSpan;
      c.dataset.l = c.closest('table').rows[0].cells[i]?.textContent || '';
    }
  };
  etiquetar();
  document.addEventListener('DOMContentLoaded', etiquetar);
}
