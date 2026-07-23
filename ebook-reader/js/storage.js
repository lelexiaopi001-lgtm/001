/**
 * 存储管理模块 - 管理书架、阅读进度、书签、设置
 */
const Storage = (() => {
  const KEYS = {
    BOOKS: 'ereader_books',
    PROGRESS: 'ereader_progress',
    BOOKMARKS: 'ereader_bookmarks',
    SETTINGS: 'ereader_settings'
  };

  // ===== 书籍管理 =====
  function getBooks() {
    try {
      return JSON.parse(localStorage.getItem(KEYS.BOOKS) || '[]');
    } catch { return []; }
  }

  function saveBooks(books) {
    localStorage.setItem(KEYS.BOOKS, JSON.stringify(books));
  }

  function addBook(book) {
    const books = getBooks();
    const exist = books.find(b => b.id === book.id);
    if (exist) return exist;
    books.unshift(book);
    saveBooks(books);
    return book;
  }

  function removeBook(bookId) {
    const books = getBooks().filter(b => b.id !== bookId);
    saveBooks(books);
    // 同时清理相关数据
    removeProgress(bookId);
    removeBookmarks(bookId);
  }

  function getBook(bookId) {
    return getBooks().find(b => b.id === bookId);
  }

  // ===== 阅读进度 =====
  function getProgress(bookId) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.PROGRESS) || '{}');
      return data[bookId] || null;
    } catch { return null; }
  }

  function saveProgress(bookId, progress) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.PROGRESS) || '{}');
      data[bookId] = { ...progress, updatedAt: Date.now() };
      localStorage.setItem(KEYS.PROGRESS, JSON.stringify(data));
    } catch { /* quota exceeded */ }
  }

  function removeProgress(bookId) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.PROGRESS) || '{}');
      delete data[bookId];
      localStorage.setItem(KEYS.PROGRESS, JSON.stringify(data));
    } catch { }
  }

  function getProgressPercent(bookId) {
    const p = getProgress(bookId);
    if (!p || !p.total || p.total === 0) return 0;
    return Math.min(100, Math.round((p.current / p.total) * 100));
  }

  // ===== 书签管理 =====
  function getBookmarks(bookId) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.BOOKMARKS) || '{}');
      return data[bookId] || [];
    } catch { return []; }
  }

  function addBookmark(bookId, bookmark) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.BOOKMARKS) || '{}');
      const list = data[bookId] || [];
      // 避免重复书签
      const exist = list.find(b => b.chapterIndex === bookmark.chapterIndex);
      if (exist) return false;
      list.push({ ...bookmark, createdAt: Date.now() });
      data[bookId] = list;
      localStorage.setItem(KEYS.BOOKMARKS, JSON.stringify(data));
      return true;
    } catch { return false; }
  }

  function removeBookmark(bookId, chapterIndex) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.BOOKMARKS) || '{}');
      const list = (data[bookId] || []).filter(b => b.chapterIndex !== chapterIndex);
      data[bookId] = list;
      localStorage.setItem(KEYS.BOOKMARKS, JSON.stringify(data));
    } catch { }
  }

  function removeBookmarks(bookId) {
    try {
      const data = JSON.parse(localStorage.getItem(KEYS.BOOKMARKS) || '{}');
      delete data[bookId];
      localStorage.setItem(KEYS.BOOKMARKS, JSON.stringify(data));
    } catch { }
  }

  function hasBookmark(bookId, chapterIndex) {
    return getBookmarks(bookId).some(b => b.chapterIndex === chapterIndex);
  }

  // ===== 阅读设置 =====
  function getSettings() {
    try {
      return JSON.parse(localStorage.getItem(KEYS.SETTINGS) || '{}');
    } catch { return {}; }
  }

  function saveSettings(settings) {
    localStorage.setItem(KEYS.SETTINGS, JSON.stringify(settings));
  }

  function getSetting(key, defaultValue) {
    const s = getSettings();
    return s[key] !== undefined ? s[key] : defaultValue;
  }

  function setSetting(key, value) {
    const s = getSettings();
    s[key] = value;
    saveSettings(s);
  }

  // ===== 导出/导入 =====
  function exportAll() {
    return {
      books: getBooks(),
      progress: JSON.parse(localStorage.getItem(KEYS.PROGRESS) || '{}'),
      bookmarks: JSON.parse(localStorage.getItem(KEYS.BOOKMARKS) || '{}'),
      settings: getSettings()
    };
  }

  function importAll(data) {
    if (data.books) saveBooks(data.books);
    if (data.progress) localStorage.setItem(KEYS.PROGRESS, JSON.stringify(data.progress));
    if (data.bookmarks) localStorage.setItem(KEYS.BOOKMARKS, JSON.stringify(data.bookmarks));
    if (data.settings) saveSettings(data.settings);
  }

  return {
    getBooks, saveBooks, addBook, removeBook, getBook,
    getProgress, saveProgress, removeProgress, getProgressPercent,
    getBookmarks, addBookmark, removeBookmark, removeBookmarks, hasBookmark,
    getSettings, saveSettings, getSetting, setSetting,
    exportAll, importAll
  };
})();