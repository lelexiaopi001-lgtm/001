/**
 * 主应用逻辑 - 书架管理、页面切换、UI 交互
 */
const App = (() => {
  // 当前打开书籍的 EPUB 数据缓存
  const epubCache = {};

  // ===== 初始化 =====
  function init() {
    Reader.applySettings();
    Reader.initScrollTracking();
    renderBookshelf();
    bindEvents();
    bindReaderEvents();
  }

  // ===== 页面切换 =====
  function showPage(pageId) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const page = document.getElementById(pageId);
    if (page) page.classList.add('active');
  }

  // ===== 书架渲染 =====
  function renderBookshelf() {
    const books = Storage.getBooks();
    const list = document.getElementById('book-list');

    if (books.length === 0) {
      list.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">📚</div>
          <p>书架空空如也</p>
          <p class="sub">点击右上角 + 添加电子书</p>
        </div>`;
      return;
    }

    list.innerHTML = books.map((book, i) => {
      const progress = Storage.getProgressPercent(book.id);
      const coverClass = `cover-${(i % 6) + 1}`;
      return `
        <div class="book-card" data-book-id="${book.id}">
          <div class="book-cover ${coverClass}">
            ${book.cover ? `<img src="${book.cover}" style="width:100%;height:100%;object-fit:cover;" alt="">` : '📖'}
            <div class="progress-bar" style="width:${progress}%"></div>
          </div>
          <div class="book-info">
            <div class="book-title">${escapeHtml(book.title)}</div>
            <div class="book-author">${escapeHtml(book.author)}</div>
          </div>
          <div class="book-actions">
            <button class="btn-icon btn-delete-book" data-book-id="${book.id}" title="删除">🗑</button>
          </div>
        </div>`;
    }).join('');
  }

  // ===== 渲染目录 =====
  function renderToc() {
    const chapters = Reader.getChapters();
    const list = document.getElementById('toc-list');
    const currentIdx = Reader.getCurrentChapterIndex();

    list.innerHTML = chapters.map((ch, i) => `
      <button class="toc-item level-${ch.level} ${i === currentIdx ? 'active' : ''}" data-index="${i}">
        ${escapeHtml(ch.title)}
      </button>
    `).join('');
  }

  // ===== 渲染书签 =====
  function renderBookmarks() {
    const bookmarks = Reader.getBookmarks();
    const list = document.getElementById('bookmark-list');

    if (bookmarks.length === 0) {
      list.innerHTML = '<div style="padding:40px;text-align:center;color:#aaa;">暂无书签</div>';
      return;
    }

    list.innerHTML = bookmarks.map((bm, i) => `
      <div class="bookmark-item" data-chapter="${bm.chapterIndex}">
        <div class="bookmark-info">
          <div class="bookmark-chapter">${escapeHtml(bm.chapterTitle)}</div>
          <div class="bookmark-time">${formatTime(bm.createdAt)}</div>
        </div>
        <button class="bookmark-del" data-chapter="${bm.chapterIndex}">✕</button>
      </div>
    `).join('');
  }

  // ===== 面板控制 =====
  function openPanel(panelId, overlayId) {
    document.getElementById(overlayId).classList.add('show');
    document.getElementById(panelId).classList.add('open');
  }

  function closePanel(panelId, overlayId) {
    document.getElementById(overlayId).classList.remove('show');
    document.getElementById(panelId).classList.remove('open');
  }

  function closeAllPanels() {
    ['toc', 'settings', 'bookmark'].forEach(name => {
      closePanel(`${name}-panel`, `${name}-overlay`);
    });
  }

  // ===== 事件绑定 =====
  function bindEvents() {
    // 添加书籍
    document.getElementById('btn-add-book').addEventListener('click', () => {
      document.getElementById('file-input').click();
    });

    document.getElementById('file-input').addEventListener('change', handleFileSelect);

    // 书籍卡片点击
    document.getElementById('book-list').addEventListener('click', (e) => {
      const card = e.target.closest('.book-card');
      if (card) {
        const bookId = card.dataset.bookId;
        openBook(bookId);
        return;
      }

      const delBtn = e.target.closest('.btn-delete-book');
      if (delBtn) {
        e.stopPropagation();
        const bookId = delBtn.dataset.bookId;
        if (confirm('确定要删除这本书吗？')) {
          Storage.removeBook(bookId);
          delete epubCache[bookId];
          renderBookshelf();
        }
      }
    });

    // 返回书架
    document.getElementById('btn-back').addEventListener('click', () => {
      showPage('bookshelf');
      closeAllPanels();
      renderBookshelf();
    });
  }

  function bindReaderEvents() {
    const readerContainer = document.getElementById('reader-container');

    // 点击中间区域切换头部/底部显示
    readerContainer.addEventListener('click', (e) => {
      if (e.target.closest('a') || e.target.closest('button') || e.target.closest('img')) return;
      const header = document.getElementById('reader-header');
      const footer = document.getElementById('reader-footer');
      const visible = header.style.display !== 'none';
      if (visible) {
        header.style.display = 'none';
        footer.style.display = 'none';
      } else {
        header.style.display = '';
        footer.style.display = '';
      }
    });

    // 目录
    document.getElementById('btn-toc').addEventListener('click', () => {
      renderToc();
      openPanel('toc-panel', 'toc-overlay');
    });
    document.getElementById('btn-close-toc').addEventListener('click', () => {
      closePanel('toc-panel', 'toc-overlay');
    });
    document.getElementById('toc-overlay').addEventListener('click', () => {
      closePanel('toc-panel', 'toc-overlay');
    });
    document.getElementById('toc-list').addEventListener('click', (e) => {
      const item = e.target.closest('.toc-item');
      if (item) {
        const index = parseInt(item.dataset.index);
        Reader.goToChapter(index);
        closePanel('toc-panel', 'toc-overlay');
      }
    });

    // 书签
    document.getElementById('btn-bookmark').addEventListener('click', () => {
      Reader.toggleBookmark();
    });
    document.getElementById('btn-bookmark').addEventListener('longpress', () => {
      renderBookmarks();
      openPanel('bookmark-panel', 'bookmark-overlay');
    });
    // 长按书签按钮打开书签列表
    let bookmarkLongPress;
    document.getElementById('btn-bookmark').addEventListener('touchstart', () => {
      bookmarkLongPress = setTimeout(() => {
        renderBookmarks();
        openPanel('bookmark-panel', 'bookmark-overlay');
      }, 600);
    });
    document.getElementById('btn-bookmark').addEventListener('touchend', () => {
      clearTimeout(bookmarkLongPress);
    });
    document.getElementById('btn-bookmark').addEventListener('touchmove', () => {
      clearTimeout(bookmarkLongPress);
    });
    document.getElementById('btn-close-bookmark').addEventListener('click', () => {
      closePanel('bookmark-panel', 'bookmark-overlay');
    });
    document.getElementById('bookmark-overlay').addEventListener('click', () => {
      closePanel('bookmark-panel', 'bookmark-overlay');
    });
    document.getElementById('bookmark-list').addEventListener('click', (e) => {
      const delBtn = e.target.closest('.bookmark-del');
      if (delBtn) {
        const idx = parseInt(delBtn.dataset.chapter);
        Reader.deleteBookmark(idx);
        renderBookmarks();
        return;
      }
      const item = e.target.closest('.bookmark-item');
      if (item) {
        const idx = parseInt(item.dataset.chapter);
        Reader.goToBookmark(idx);
        closePanel('bookmark-panel', 'bookmark-overlay');
      }
    });

    // 设置
    document.getElementById('btn-settings').addEventListener('click', () => {
      openPanel('settings-panel', 'settings-overlay');
    });
    document.getElementById('btn-close-settings').addEventListener('click', () => {
      closePanel('settings-panel', 'settings-overlay');
    });
    document.getElementById('settings-overlay').addEventListener('click', () => {
      closePanel('settings-panel', 'settings-overlay');
    });

    // 字体大小
    document.getElementById('btn-font-smaller').addEventListener('click', () => Reader.adjustFontSize(-2));
    document.getElementById('btn-font-larger').addEventListener('click', () => Reader.adjustFontSize(2));

    // 行间距
    document.getElementById('btn-line-smaller').addEventListener('click', () => Reader.adjustLineHeight(-1));
    document.getElementById('btn-line-larger').addEventListener('click', () => Reader.adjustLineHeight(1));

    // 页边距
    document.getElementById('btn-margin-smaller').addEventListener('click', () => Reader.adjustMargin(-1));
    document.getElementById('btn-margin-larger').addEventListener('click', () => Reader.adjustMargin(1));

    // 主题
    document.querySelectorAll('.theme-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        Reader.setTheme(btn.dataset.theme);
      });
    });

    // 上一章/下一章
    document.getElementById('btn-prev').addEventListener('click', () => Reader.prevChapter());
    document.getElementById('btn-next').addEventListener('click', () => Reader.nextChapter());

    // 键盘快捷键
    document.addEventListener('keydown', (e) => {
      const readerPage = document.getElementById('reader-page');
      if (!readerPage.classList.contains('active')) return;

      switch (e.key) {
        case 'ArrowLeft': Reader.prevChapter(); break;
        case 'ArrowRight': Reader.nextChapter(); break;
        case 'Escape': showPage('bookshelf'); closeAllPanels(); renderBookshelf(); break;
      }
    });
  }

  // ===== 文件处理 =====
  async function handleFileSelect(e) {
    const files = e.target.files;
    if (!files.length) return;

    for (const file of files) {
      try {
        if (file.name.endsWith('.epub')) {
          await handleEpubFile(file);
        } else if (file.name.endsWith('.txt')) {
          await handleTxtFile(file);
        }
      } catch (err) {
        alert(`解析失败: ${file.name}\n${err.message}`);
      }
    }

    renderBookshelf();
    e.target.value = '';
  }

  async function handleEpubFile(file) {
    const bookData = await EpubParser.parse(file);
    const cover = await EpubParser.extractCover(bookData);

    const book = {
      id: file.name + '_' + file.size + '_' + Date.now(),
      title: bookData.metadata.title || file.name.replace('.epub', ''),
      author: bookData.metadata.creator || '未知作者',
      format: 'epub',
      cover,
      fileSize: file.size,
      addedAt: Date.now()
    };

    Storage.addBook(book);
    epubCache[book.id] = bookData;
  }

  async function handleTxtFile(file) {
    const text = await file.text();
    const lines = text.split('\n');
    const title = file.name.replace('.txt', '');
    const chapters = parseTxtChapters(lines, title);

    const bookData = {
      metadata: { title, creator: '未知作者', language: 'zh' },
      chapters,
      _zip: null
    };

    const book = {
      id: file.name + '_' + file.size + '_' + Date.now(),
      title,
      author: '未知作者',
      format: 'txt',
      cover: null,
      fileSize: file.size,
      addedAt: Date.now()
    };

    Storage.addBook(book);
    epubCache[book.id] = bookData;
  }

  /**
   * 将 TXT 文本按章节分割
   */
  function parseTxtChapters(lines, defaultTitle) {
    const chapters = [];
    const chapterRe = /^(第[零一二三四五六七八九十百千万\d]+[章节回卷部篇集]|序[言章]|前言|后记|尾声|楔子|引子|尾声|番外|附录|跋|Chapter\s*\d+|Part\s*\d+)/i;

    let currentTitle = '开始';
    let currentLines = [];

    for (const line of lines) {
      const trimmed = line.trim();
      if (chapterRe.test(trimmed) && trimmed.length < 50) {
        if (currentLines.length > 0) {
          chapters.push({
            index: chapters.length,
            idref: '',
            href: '',
            title: currentTitle,
            content: `<h2>${currentTitle}</h2>` + currentLines.map(l => `<p>${escapeHtml(l)}</p>`).join(''),
            level: 0
          });
        }
        currentTitle = trimmed;
        currentLines = [];
      } else {
        if (trimmed) currentLines.push(trimmed);
      }
    }

    // 最后一章
    if (currentLines.length > 0) {
      chapters.push({
        index: chapters.length,
        idref: '',
        href: '',
        title: currentTitle,
        content: `<h2>${currentTitle}</h2>` + currentLines.map(l => `<p>${escapeHtml(l)}</p>`).join(''),
        level: 0
      });
    }

    // 如果没有章节，整个文本作为一章
    if (chapters.length === 0) {
      chapters.push({
        index: 0,
        idref: '',
        href: '',
        title: defaultTitle,
        content: lines.filter(l => l.trim()).map(l => `<p>${escapeHtml(l.trim())}</p>`).join(''),
        level: 0
      });
    }

    return chapters;
  }

  // ===== 打开书籍 =====
  async function openBook(bookId) {
    const book = Storage.getBook(bookId);
    if (!book) return;

    let bookData = epubCache[bookId];

    if (!bookData) {
      // 需要重新加载文件 - 提示用户
      alert('书籍数据已过期，请重新添加该文件。');
      return;
    }

    Reader.loadBook(bookData);
    showPage('reader-page');
    Reader.renderChapter();
    renderToc();
  }

  // ===== 工具函数 =====
  function escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  function formatTime(ts) {
    if (!ts) return '';
    const d = new Date(ts);
    const pad = n => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }

  // ===== 拖拽添加书籍 =====
  function initDragDrop() {
    document.addEventListener('dragover', e => {
      e.preventDefault();
      e.stopPropagation();
    });

    document.addEventListener('drop', async (e) => {
      e.preventDefault();
      e.stopPropagation();

      const files = Array.from(e.dataTransfer.files).filter(
        f => f.name.endsWith('.epub') || f.name.endsWith('.txt')
      );

      if (files.length === 0) return;

      for (const file of files) {
        try {
          if (file.name.endsWith('.epub')) {
            await handleEpubFile(file);
          } else if (file.name.endsWith('.txt')) {
            await handleTxtFile(file);
          }
        } catch (err) {
          console.error('解析失败:', file.name, err);
        }
      }

      renderBookshelf();
    });
  }

  // 启动
  init();
  initDragDrop();

  return { showPage, renderBookshelf, renderToc, renderBookmarks };
})();