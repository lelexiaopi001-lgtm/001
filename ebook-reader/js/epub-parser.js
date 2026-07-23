/**
 * EPUB 解析器 - 解析 EPUB 文件，提取元数据、目录和章节内容
 */
const EpubParser = (() => {

  /**
   * 解析 EPUB 文件
   * @param {File|ArrayBuffer} file - EPUB 文件或 ArrayBuffer
   * @returns {Promise<Object>} 解析后的书籍对象
   */
  async function parse(file) {
    const arrayBuffer = file instanceof File ? await file.arrayBuffer() : file;
    const zip = await JSZip.loadAsync(arrayBuffer);

    // 1. 找到 container.xml 确定 rootfile 路径
    const containerXml = await zip.file('META-INF/container.xml')?.async('string');
    if (!containerXml) throw new Error('无效的 EPUB 文件：缺少 container.xml');

    const rootfilePath = parseRootfilePath(containerXml);
    if (!rootfilePath) throw new Error('无法找到 rootfile 路径');

    // 2. 解析 rootfile (通常是 content.opf)
    const rootDir = rootfilePath.includes('/') ? rootfilePath.substring(0, rootfilePath.lastIndexOf('/') + 1) : '';
    const opfXml = await zip.file(rootfilePath)?.async('string');
    if (!opfXml) throw new Error('无法读取 OPF 文件');

    const opf = parseOpf(opfXml);

    // 3. 提取元数据
    const metadata = {
      title: opf.title || '未知书名',
      creator: opf.creator || '未知作者',
      language: opf.language || 'zh',
      publisher: opf.publisher || '',
      description: opf.description || '',
      coverHref: null
    };

    // 4. 解析 manifest，找到封面和所有内容文件
    const manifest = parseManifest(opfXml);
    const spine = parseSpine(opfXml);

    // 找到封面图片
    metadata.coverHref = findCover(opf, manifest, rootDir);

    // 5. 解析 NCX/NAV 获取目录
    const toc = await parseToc(zip, opf, rootDir, manifest);

    // 6. 构建章节列表
    const chapters = await buildChapters(zip, spine, manifest, rootDir, toc);

    return {
      metadata,
      manifest,
      spine,
      toc,
      chapters,
      rootDir,
      _zip: zip
    };
  }

  /**
   * 解析 container.xml 获取 rootfile 路径
   */
  function parseRootfilePath(xml) {
    const match = xml.match(/full-path="([^"]+)"/);
    return match ? match[1] : null;
  }

  /**
   * 解析 OPF 基本元数据
   */
  function parseOpf(xml) {
    const getTag = (tag) => {
      const m = xml.match(new RegExp(`<${tag}[^>]*>([^<]*)</${tag}>`, 'i'));
      return m ? m[1].trim() : '';
    };
    const getDcTag = (tag) => {
      const m = xml.match(new RegExp(`<dc:${tag}[^>]*>([^<]*)</dc:${tag}>`, 'i'));
      return m ? m[1].trim() : '';
    };

    return {
      title: getTag('title') || getDcTag('title'),
      creator: getTag('creator') || getDcTag('creator'),
      language: getTag('language') || getDcTag('language'),
      publisher: getTag('publisher') || getDcTag('publisher'),
      description: getTag('description') || getDcTag('description'),
      coverId: (xml.match(/<meta[^>]*name="cover"[^>]*content="([^"]+)"/i) || [])[1] || ''
    };
  }

  /**
   * 解析 manifest
   */
  function parseManifest(xml) {
    const items = {};
    const re = /<item[^>]*>/gi;
    let match;
    while ((match = re.exec(xml)) !== null) {
      const item = match[0];
      const id = (item.match(/id="([^"]+)"/) || [])[1];
      const href = (item.match(/href="([^"]+)"/) || [])[1];
      const mediaType = (item.match(/media-type="([^"]+)"/) || [])[1];
      if (id && href) {
        items[id] = { id, href, mediaType };
      }
    }
    return items;
  }

  /**
   * 解析 spine（阅读顺序）
   */
  function parseSpine(xml) {
    const ids = [];
    const re = /<itemref[^>]*idref="([^"]+)"/gi;
    let match;
    while ((match = re.exec(xml)) !== null) {
      ids.push(match[1]);
    }
    return ids;
  }

  /**
   * 查找封面图片
   */
  function findCover(opf, manifest, rootDir) {
    // 方式1: 通过 cover meta 查找
    if (opf.coverId && manifest[opf.coverId]) {
      return rootDir + manifest[opf.coverId].href;
    }
    // 方式2: 查找 id 包含 cover 的图片
    for (const key of Object.keys(manifest)) {
      if (key.toLowerCase().includes('cover') && manifest[key].mediaType?.startsWith('image/')) {
        return rootDir + manifest[key].href;
      }
    }
    // 方式3: 查找 href 包含 cover 的图片
    for (const key of Object.keys(manifest)) {
      if (manifest[key].href?.toLowerCase().includes('cover') && manifest[key].mediaType?.startsWith('image/')) {
        return rootDir + manifest[key].href;
      }
    }
    return null;
  }

  /**
   * 解析目录 (NCX 或 NAV)
   */
  async function parseToc(zip, opf, rootDir, manifest) {
    // 优先使用 NCX
    let ncxHref = null;
    for (const key of Object.keys(manifest)) {
      if (manifest[key].mediaType === 'application/x-dtbncx+xml') {
        ncxHref = rootDir + manifest[key].href;
        break;
      }
    }

    // 也尝试从 spine 属性中找
    if (!ncxHref) {
      const spineMatch = opf.spineToc || '';
      if (spineMatch && manifest[spineMatch]) {
        ncxHref = rootDir + manifest[spineMatch].href;
      }
    }

    if (ncxHref) {
      const ncxXml = await zip.file(ncxHref)?.async('string');
      if (ncxXml) return parseNcx(ncxXml, rootDir);
    }

    // 回退：尝试 NAV (EPUB3)
    for (const key of Object.keys(manifest)) {
      if (manifest[key].properties?.includes('nav') || manifest[key].href?.includes('nav')) {
        const navHref = rootDir + manifest[key].href;
        const navXml = await zip.file(navHref)?.async('string');
        if (navXml) {
          const nav = parseNav(navXml, rootDir);
          if (nav.length > 0) return nav;
        }
      }
    }

    return [];
  }

  /**
   * 解析 NCX 目录
   */
  function parseNcx(xml, rootDir) {
    const toc = [];
    const navMap = xml.match(/<navMap[^>]*>([\s\S]*)<\/navMap>/i);
    if (!navMap) return toc;

    const navPoints = navMap[1].match(/<navPoint[^>]*>[\s\S]*?<\/navPoint>/gi) || [];

    function parseNavPoint(match, level) {
      const id = (match.match(/id="([^"]+)"/) || [])[1] || '';
      const playOrder = parseInt((match.match(/playOrder="(\d+)"/) || [])[1]) || 0;
      const label = (match.match(/<navLabel>[\s\S]*?<text>([\s\S]*?)<\/text>/i) || [])[1] || '';
      const src = (match.match(/<content[^>]*src="([^"]+)"/) || [])[1] || '';
      const cleanSrc = src.split('#')[0];

      const item = {
        id,
        label: label.replace(/<[^>]+>/g, '').trim(),
        href: rootDir + cleanSrc,
        playOrder,
        level,
        children: []
      };

      // 递归解析子 navPoint
      const inner = match.match(/<navPoint[^>]*>[\s\S]*?<\/navPoint>/gi);
      if (inner) {
        const rest = match.replace(/<navPoint[\s\S]*$/, '');
        const children = match.match(/(<navPoint[^>]*>[\s\S]*?<\/navPoint>)/gi) || [];
        children.forEach(child => {
          item.children.push(parseNavPoint(child, level + 1));
        });
      }

      return item;
    }

    navPoints.forEach(np => {
      toc.push(parseNavPoint(np, 0));
    });

    // 扁平化
    return flattenToc(toc);
  }

  function flattenToc(items, level = 0) {
    const result = [];
    items.forEach(item => {
      result.push({ ...item, level, children: undefined });
      if (item.children && item.children.length > 0) {
        result.push(...flattenToc(item.children, level + 1));
      }
    });
    return result;
  }

  /**
   * 解析 NAV (EPUB3) 目录
   */
  function parseNav(xml, rootDir) {
    const toc = [];
    const navRe = /<nav[^>]*epub:type="toc"[^>]*>([\s\S]*?)<\/nav>/i;
    const nav = xml.match(navRe);
    if (!nav) return toc;

    const olMatch = nav[1].match(/<ol[^>]*>([\s\S]*?)<\/ol>/i);
    if (!olMatch) return toc;

    const items = olMatch[1].match(/<li[^>]*>[\s\S]*?<\/li>/gi) || [];
    items.forEach(li => {
      const aMatch = li.match(/<a[^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/i);
      if (aMatch) {
        toc.push({
          id: '',
          label: aMatch[2].replace(/<[^>]+>/g, '').trim(),
          href: rootDir + aMatch[1].split('#')[0],
          playOrder: toc.length + 1,
          level: 0
        });
      }
    });

    return toc;
  }

  /**
   * 构建章节内容
   */
  async function buildChapters(zip, spine, manifest, rootDir, toc) {
    const chapters = [];

    for (let i = 0; i < spine.length; i++) {
      const idref = spine[i];
      const item = manifest[idref];
      if (!item) continue;

      const href = rootDir + item.href;
      const html = await zip.file(href)?.async('string');
      if (!html) continue;

      // 提取 body 内容
      const bodyMatch = html.match(/<body[^>]*>([\s\S]*?)<\/body>/i);
      const content = bodyMatch ? bodyMatch[1] : html;

      // 查找对应的目录项
      const tocEntry = toc.find(t => t.href === href);

      chapters.push({
        index: i,
        idref,
        href,
        title: tocEntry?.label || `第${i + 1}章`,
        content: cleanHtml(content, href),
        level: tocEntry?.level || 0
      });
    }

    // 如果没有从 spine 解析到章节，使用目录
    if (chapters.length === 0 && toc.length > 0) {
      for (let i = 0; i < toc.length; i++) {
        const entry = toc[i];
        const html = await zip.file(entry.href)?.async('string');
        if (html) {
          const bodyMatch = html.match(/<body[^>]*>([\s\S]*?)<\/body>/i);
          const content = bodyMatch ? bodyMatch[1] : html;
          chapters.push({
            index: i,
            idref: entry.id,
            href: entry.href,
            title: entry.label,
            content: cleanHtml(content, entry.href),
            level: entry.level
          });
        }
      }
    }

    return chapters;
  }

  /**
   * 清理 HTML 内容
   */
  function cleanHtml(html, baseHref) {
    let cleaned = html;

    // 修正图片路径
    const baseDir = baseHref.substring(0, baseHref.lastIndexOf('/') + 1);
    cleaned = cleaned.replace(/src="([^"]+)"/gi, (match, src) => {
      if (src.startsWith('http') || src.startsWith('data:')) return match;
      return `src="${baseDir}${src}"`;
    });

    // 移除 script 标签
    cleaned = cleaned.replace(/<script[\s\S]*?<\/script>/gi, '');
    // 移除 svg 标签（太大）
    cleaned = cleaned.replace(/<svg[\s\S]*?<\/svg>/gi, '[SVG]');

    return cleaned;
  }

  /**
   * 从 EPUB zip 中提取封面图片 (base64)
   */
  async function extractCover(bookData) {
    if (!bookData._zip || !bookData.metadata.coverHref) return null;
    try {
      const file = bookData._zip.file(bookData.metadata.coverHref);
      if (!file) return null;
      const blob = await file.async('base64');
      const mediaType = file.name.endsWith('.png') ? 'image/png' :
                        file.name.endsWith('.gif') ? 'image/gif' :
                        file.name.endsWith('.webp') ? 'image/webp' : 'image/jpeg';
      return `data:${mediaType};base64,${blob}`;
    } catch {
      return null;
    }
  }

  return { parse, extractCover };
})();