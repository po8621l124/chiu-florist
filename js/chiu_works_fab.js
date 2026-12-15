/* 作品頁（works.html 與各分類頁 works/<分類>.html）共用：
   手機往下捲過分類列後，左下角出現「篩選」按鈕，點開底部面板切換分類 */
(function () {
    var filterBar = document.querySelector('.chw_filter');
    var grid = document.querySelector('.chw_grid');
    if (!filterBar || !grid) return;
    var links = [].slice.call(filterBar.querySelectorAll('a'));
    var cur = filterBar.querySelector('[aria-current="page"] span');

    var fab = document.createElement('button');
    fab.type = 'button'; fab.className = 'chw_fab'; fab.setAttribute('aria-haspopup', 'dialog');
    fab.innerHTML = '<span>篩選</span><b></b><i aria-hidden="true"></i>';
    fab.querySelector('b').textContent = cur ? cur.textContent : '全部';

    var sheet = document.createElement('div');
    sheet.className = 'chw_sheet'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-label', '作品分類');
    sheet.innerHTML = '<button class="chw_sheet_bg" type="button" aria-label="關閉"></button><div class="chw_sheet_panel"><p>Categories</p><ul></ul></div>';
    var sheetLinks = links.map(function (a) {
        var c = a.cloneNode(true);
        var li = document.createElement('li'); li.appendChild(c); sheet.querySelector('ul').appendChild(li);
        return c;
    });
    document.body.appendChild(fab); document.body.appendChild(sheet);

    function openSheet() {
        sheet.classList.add('is-open');
        var on = sheet.querySelector('[aria-current=page]');
        setTimeout(function () { (on || sheetLinks[0]).focus(); }, 100);
    }
    function closeSheet() { sheet.classList.remove('is-open'); }
    fab.addEventListener('click', openSheet);
    sheet.querySelector('.chw_sheet_bg').addEventListener('click', closeSheet);
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && sheet.classList.contains('is-open')) { closeSheet(); fab.focus(); }
    });

    function fabVisible() {
        var fr = filterBar.getBoundingClientRect(), gr = grid.getBoundingClientRect();
        fab.classList.toggle('is-show', fr.bottom < 0 && gr.bottom > window.innerHeight * 0.6);
    }
    window.addEventListener('scroll', fabVisible, { passive: true });
    fabVisible();
})();
