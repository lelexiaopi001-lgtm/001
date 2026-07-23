/**
 * 阅读器引擎 - 管理阅读状态、章节切换、内容渲染
 */
const Reader = (() => {
  let bookData = null;
  let currentChapterIndex = 0;
  let listeners = [];

  // ===== 状态管理 =====
  function on(event, callback) {
    listeners.push({ event, callback });
  }

  function emit(event, data) {
    listeners.filter(l => l.event === event).forEach(l => l.callback(data));
  }

  function off(event, callback) {
    listeners = listeners.filter(l => !(l.event === event && l.callback === callback));
  }

  // ===== 加载书籍 =====
  function loadBook(data) {
    bookData = data;
    currentChapterIndex = 0;

    // 恢复上次阅读进度
    const progress = Storage.getProgress(data.metadata.title);
    if (progress && progress.chapterIndex !== undefined) {
      const ch = bookData.chapters[progress.chapterIndex];
      if (ch) {
        currentChapterIndex = progress.chapterIndex;
      }
    }
  }

  function getBookData() {
    return bookData;
  }

  function getMetadata() {
    return bookData ? bookData.metadata : null;
  }

  // ===== 章节操作 =====
  function getChapters() {
    return bookData ? bookData.chapters : [];
  }

  function getCurrentChapter() {
    if (!bookData || !bookData.chapters.length) return null;
    return bookData.chapters[currentChapterIndex];
  }

  function getCurrentChapterIndex() {
    return currentChapterIndex;
  }

  function getTotalChapters() {
    return bookData ? bookData.chapters.length : 0;
  }

  function goToChapter(index) {
    if (!bookData) return false;
    if (index < 0 || index >= bookData.chapters.length) return false;
    currentChapterIndex = index;
    renderChapter();
    saveProgress();
    emit('chapterChanged', { index, chapter: bookData.chapters[index] });
    return true;
  }

  function nextChapter() {
    return goToChapter(currentChapterIndex + 1);
  }

  function prevChapter() {
    return goToChapter(currentChapterIndex - 1);
  }

  // ===== 渲染 =====
  function renderChapter() {
    const container = document.getElementById('reader-content');
    const chapter = getCurrentChapter();
    if (!chapter || !container) return;

    // 渲染章节内容
    container.innerHTML = chapter.content;

    // 滚动到顶部
    const readerContainer = document.getElementById('reader-container');
    if (readerContainer) readerContainer.scrollTop = 0;

    // 更新标题
    const headerTitle = document.getElementById('header-title');
    if (headerTitle) {
      headerTitle.textContent = chapter.title;
    }

    // 更新进度显示
    updateProgressDisplay();

    // 更新目录高亮
    emit('chapterChanged', { index: currentChapterIndex, chapter });

    // 更新书签按钮
    updateBookmarkBtn();
  }

  function renderChapterContent(index) {
    const chapter = bookData?.chapters[index];
    if (!chapter) return '';
    return chapter.content;
  }

  // ===== 进度 =====
  function saveProgress() {
    if (!bookData) return;
    const total = bookData.chapters.length;
    Storage.saveProgress(bookData.metadata.title, {
      chapterIndex: currentChapterIndex,
      chapterTitle: getCurrentChapter()?.title || '',
      current: currentChapterIndex + 1,
      total
    });
    updateProgressDisplay();
  }

  function updateProgressDisplay() {
    const el = document.getElementById('progress-text');
    if (!el || !bookData) return;
    const total = bookData.chapters.length;
    const percent = total > 0 ? Math.round(((currentChapterIndex + 1) / total) * 100) : 0;
    el.textContent = `${currentChapterIndex + 1}/${total} · ${percent}%`;
  }

  function getProgressPercent() {
    if (!bookData) return 0;
    const total = bookData.chapters.length;
    return total > 0 ? Math.round(((currentChapterIndex + 1) / total) * 100) : 0;
  }

  // ===== 书签 =====
  function toggleBookmark() {
    if (!bookData) return;
    const ch = getCurrentChapter();
    if (!ch) return;

    const bookId = bookData.metadata.title;
    if (Storage.hasBookmark(bookId, currentChapterIndex)) {
      Storage.removeBookmark(bookId, currentChapterIndex);
    } else {
      Storage.addBookmark(bookId, {
        chapterIndex: currentChapterIndex,
        chapterTitle: ch.title
      });
    }
    updateBookmarkBtn();
    emit('bookmarkChanged', {});
  }

  function updateBookmarkBtn() {
    const btn = document.getElementById('btn-bookmark');
    if (!btn || !bookData) return;
    const has = Storage.hasBookmark(bookData.metadata.title, currentChapterIndex);
    btn.textContent = has ? '★' : '☆';
    btn.style.color = has ? '#f0a500' : '';
  }

  function getBookmarks() {
    if (!bookData) return [];
    return Storage.getBookmarks(bookData.metadata.title);
  }

  function goToBookmark(chapterIndex) {
    return goToChapter(chapterIndex);
  }

  function deleteBookmark(chapterIndex) {
    if (!bookData) return;
    Storage.removeBookmark(bookData.metadata.title, chapterIndex);
    updateBookmarkBtn();
    emit('bookmarkChanged', {});
  }

  // ===== 滚动进度保存 =====
  let scrollSaveTimer = null;
  function initScrollTracking() {
    const container = document.getElementById('reader-container');
    if (!container) return;

    container.addEventListener('scroll', () => {
      if (scrollSaveTimer) clearTimeout(scrollSaveTimer);
      scrollSaveTimer = setTimeout(() => {
        if (!bookData) return;
        const scrollPercent = container.scrollTop / (container.scrollHeight - container.clientHeight);
        Storage.saveProgress(bookData.metadata.title, {
          chapterIndex: currentChapterIndex,
          chapterTitle: getCurrentChapter()?.title || '',
          current: currentChapterIndex + 1,
          total: bookData.chapters.length,
          scrollPercent: Math.round(scrollPercent * 100)
        });
      }, 500);
    });
  }

  // ===== 设置应用 =====
  function applySettings() {
    const root = document.documentElement.style;
    const fontSize = Storage.getSetting('fontSize', 18);
    const lineHeight = Storage.getSetting('lineHeight', 1.8);
    const margin = Storage.getSetting('margin', 16);
    const theme = Storage.getSetting('theme', 'light');

    root.setProperty('--font-size', fontSize + 'px');
    root.setProperty('--line-height', lineHeight);
    root.setProperty('--margin', margin + 'px');

    // 主题
    document.body.className = document.body.className.replace(/theme-\w+/g, '');
    document.body.classList.add('theme-' + theme);

    // 更新标签
    const fl = document.getElementById('font-size-label');
    const ll = document.getElementById('line-height-label');
    const ml = document.getElementById('margin-label');
    if (fl) fl.textContent = fontSize + 'px';
    if (ll) ll.textContent = lineHeight;
    if (ml) ml.textContent = margin + 'px';

    // 更新主题按钮
    document.querySelectorAll('.theme-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.theme === theme);
    });
  }

  function adjustFontSize(delta) {
    const current = Storage.getSetting('fontSize', 18);
    const next = Math.max(12, Math.min(32, current + delta));
    Storage.setSetting('fontSize', next);
    applySettings();
  }

  function adjustLineHeight(delta) {
    const current = Storage.getSetting('lineHeight', 1.8);
    const next = Math.round((Math.max(1.2, Math.min(3.0, current + delta * 0.1))) * 10) / 10;
    Storage.setSetting('lineHeight', next);
    applySettings();
  }

  function adjustMargin(delta) {
    const current = Storage.getSetting('margin', 16);
    const next = Math.max(8, Math.min(40, current + delta * 4));
    Storage.setSetting('margin', next);
    applySettings();
  }

  function setTheme(theme) {
    Storage.setSetting('theme', theme);
    applySettings();
  }

  return {
    on, off, emit,
    loadBook, getBookData, getMetadata,
    getChapters, getCurrentChapter, getCurrentChapterIndex, getTotalChapters,
    goToChapter, nextChapter, prevChapter,
    renderChapter, renderChapterContent,
    saveProgress, getProgressPercent,
    toggleBookmark, getBookmarks, goToBookmark, deleteBookmark, updateBookmarkBtn,
    initScrollTracking, applySettings,
    adjustFontSize, adjustLineHeight, adjustMargin, setTheme
  };
})();