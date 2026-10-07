(() => {
  const tools = document.querySelector('.publication-tools');
  if (!tools) return;
  const search = document.querySelector('#paper-search');
  const type = document.querySelector('#paper-type');
  const year = document.querySelector('#paper-year');
  const papers = [...document.querySelectorAll('#publication-list .publication')];
  const sections = [...document.querySelectorAll('.publication-year')];
  const update = () => {
    const words = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    papers.forEach(paper => {
      const matches = words.every(word => paper.dataset.search.toLocaleLowerCase().includes(word))
        && (type.value === 'all' || paper.dataset.type === type.value)
        && (year.value === 'all' || paper.dataset.year === year.value);
      paper.hidden = !matches;
      if (matches) count++;
    });
    sections.forEach(section => { section.hidden = ![...section.querySelectorAll('.publication')].some(paper => !paper.hidden); });
    document.querySelector('#paper-count').textContent = `${count} publication${count === 1 ? '' : 's'}`;
    document.querySelector('#no-results').hidden = count !== 0;
  };
  tools.hidden = false;
  search.addEventListener('input', update);
  type.addEventListener('change', update);
  year.addEventListener('change', update);
  document.querySelector('#reset-filters').addEventListener('click', () => {
    search.value = ''; type.value = 'all'; year.value = 'all'; update(); search.focus();
  });
  update();
})();
