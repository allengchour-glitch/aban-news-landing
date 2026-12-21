import { Component } from '@theme/component';
import { ThemeEvents, QuantitySelectorUpdateEvent } from '@theme/events';
import { morph } from '@theme/morph';
import { onAnimationEnd } from '@theme/utilities';

/**
 * @typedef {Object} ProductVariant
 * @property {string|number} [id] - Variant ID
 * @property {string} [title] - Variant title
 * @property {string} [name] - Variant name
 * @property {boolean} [available] - Whether variant is available
 * @property {Object} [featured_media] - Featured media object
 * @property {Object} [featured_media.preview_image] - Preview image data
 * @property {string} [featured_media.preview_image.src] - Image source URL
 * @property {string} [featured_media.alt] - Alt text for the image
 */

/**
 * @typedef {HTMLElement & {
 *   source: Element,
 *   destination: Element,
 *   useSourceSize: string | boolean
 * }} FlyToCart
 */

/**
 * @typedef {Object} StickyAddToCartRefs
 * @property {HTMLElement} stickyBar - The floating bar container
 * @property {HTMLButtonElement} addToCartButton - Sticky bar's button
 * @property {HTMLElement} quantityDisplay - Quantity display container
 * @property {HTMLElement} quantityNumber - Quantity number element
 * @property {HTMLImageElement} productImage - Product image element
 */

/**
 * A custom element that manages a sticky add-to-cart bar.
 * Shows when the main buy buttons scroll out of view.
 *
 * @extends {Component<StickyAddToCartRefs>}
 */
class StickyAddToCartComponent extends Component {
  requiredRefs = ['stickyBar', 'addToCartButton', 'quantityDisplay', 'quantityNumber'];

  /** @type {IntersectionObserver | null} */
  #buyButtonsIntersectionObserver = null;

  /** @type {IntersectionObserver | null} */
  #mainBottomObserver = null;

  /** @type {number | undefined} */
  #resetTimeout;

  /** @type {boolean} */
  #isStuck = false;

  /** @type {number | null} */
  #animationTimeout = null;

  /** @type {AbortController} */
  #abortController = new AbortController();

  /** @type {HTMLButtonElement | null} */
  #targetAddToCartButton = null;

  /** @type {number} */
  #currentQuantity = 1;

  /** @type {boolean} */
  #hiddenByBottom = false;

  /* LuxeStyle 25.11.2026: Handy zeigt die Leiste schon, bevor die Kaufknöpfe erreicht sind (Knopf lag bei 1'222–1'790 px). */
  #earlyMobile = false;
  /* LX-KAUFLEISTE-0312: hat die Besucherin selbst eine Ausfuehrung gewaehlt? Dann legt der Tipp direkt ein (statt noch einmal zu springen). */
  #lxGewaehlt = false;
  /* LX-KAUFLEISTE-ZWEITER-TIPP-0712: der erste Tipp (Sprung zur Auswahl) ist erfolgt; der naechste legt die angezeigte Ausfuehrung ein. */
  #lxBereit = false;
  #lxBereitSeit = 0;
  /** @type {HTMLElement | null} */
  #buyButtonsBlock = null;

  connectedCallback() {
    super.connectedCallback();

    this.#setupIntersectionObserver();

    const { signal } = this.#abortController;
    const target = this.closest('.shopify-section');
    target?.addEventListener(ThemeEvents.variantUpdate, this.#handleVariantUpdate, { signal });
    target?.addEventListener(ThemeEvents.variantSelected, this.#handleVariantSelected, { signal });

    document.addEventListener(ThemeEvents.cartUpdate, this.#handleCartAddComplete, { signal });
    document.addEventListener(ThemeEvents.cartError, this.#handleCartAddComplete, { signal });
    document.addEventListener(ThemeEvents.quantitySelectorUpdate, this.#handleQuantityUpdate, { signal });

    this.#getInitialQuantity();

    /* LX-KAUFLEISTE-VARIANTE-2112: Ankunft mit ?variant=<ID> (z. B. Google-Shopping-Anzeige) gilt als gewaehlte Ausfuehrung,
       wenn sie der angezeigten entspricht → Leiste zeigt sofort «In den Warenkorb», der erste Tipp legt ein.
       Ohne ?variant bleibt LX-KAUFLEISTE-0312/ZWEITER-TIPP-0712 (erster Tipp springt zur Auswahl). Ruecknahme: Block loeschen. */
    if (this.dataset.lxLeiste === 'an') {
      try {
        const lxUrlVariante = new URLSearchParams(window.location.search).get('variant');
        if (lxUrlVariante && lxUrlVariante === String(this.dataset.currentVariantId || '')) {
          this.#lxGewaehlt = true;
          this.#lxLabel();
        }
      } catch (e) {
        /* nie die Leiste blockieren */
      }
    }
    /* /LX-KAUFLEISTE-VARIANTE-2112 */
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.#buyButtonsIntersectionObserver?.disconnect();
    this.#mainBottomObserver?.disconnect();
    this.#abortController.abort();
    if (this.#animationTimeout) {
      clearTimeout(this.#animationTimeout);
    }
  }

  /**
   * Sets up the IntersectionObserver to watch the buy buttons visibility
   */
  #setupIntersectionObserver() {
    const productForm = this.#getProductForm();
    if (!productForm) return;

    const buyButtonsBlock = productForm.closest('.buy-buttons-block');
    if (!buyButtonsBlock) return;

    // In themes migrated from 2.0, the footer element doesn't exist
    const footer = document.querySelector('footer') ?? document.querySelector('[class*="footer-group"]');
    if (!footer) return;

    // Observer for buy buttons visibility
    this.#buyButtonsIntersectionObserver = new IntersectionObserver((entries) => {
      const [entry] = entries;
      if (!entry) return;

      // Only show sticky bar if buy buttons have been scrolled past (above viewport)
      if (!entry.isIntersecting && !this.#isStuck) {
        // Check if the element is above the viewport (scrolled past) or below (not yet reached)
        const rect = entry.target.getBoundingClientRect();
        if (rect.bottom < 0 || rect.top < 0) {
          // Element is above viewport - show sticky bar
          this.#earlyMobile = false;
          this.#showStickyBar();
        } else if (rect.top >= window.innerHeight && window.matchMedia('(max-width: 749px)').matches) {
          // LuxeStyle: Handy, Kaufknöpfe noch unterhalb des Bildschirms - Leiste schon zeigen
          this.#earlyMobile = true;
          this.#showStickyBar();
        }
      } else if (entry.isIntersecting && this.#isStuck) {
        this.#hiddenByBottom = false;
        this.#earlyMobile = false;
        this.#hideStickyBar();
      }
    });

    // Observer for footer visibility - hides sticky bar at page bottom
    this.#mainBottomObserver = new IntersectionObserver(
      (entries) => {
        const [entry] = entries;
        if (!entry) return;

        if (entry.isIntersecting && this.#isStuck) {
          this.#hiddenByBottom = true;
          this.#hideStickyBar();
        } else if (!entry.isIntersecting && this.#hiddenByBottom) {
          // Footer out of view - check if we should show sticky bar again
          const rect = buyButtonsBlock.getBoundingClientRect();
          // Only show if buy buttons are above the viewport (scrolled past)
          if (rect.bottom < 0 || rect.top < 0) {
            this.#hiddenByBottom = false;
            this.#showStickyBar();
          }
        }
      },
      {
        rootMargin: '200px 0px 0px 0px',
      }
    );

    this.#buyButtonsBlock = buyButtonsBlock;
    this.#buyButtonsIntersectionObserver.observe(buyButtonsBlock);
    this.#mainBottomObserver.observe(footer);
    this.#targetAddToCartButton = productForm.querySelector('[ref="addToCartButton"]');
  }

  // Public action handlers
  /**
   * Handles the add to cart button click in the sticky bar
   */
  handleAddToCartClick = async () => {
    if (!this.#targetAddToCartButton) return;
    // LuxeStyle: früh gezeigte Leiste + Produkt mit Auswahl → erst zur Auswahl springen, nie still die erste Variante einlegen
    // LX-KAUFLEISTE-ZWEITER-TIPP-0712: Tipp 1 springt zur Auswahl und merkt es sich, Tipp 2 legt die angezeigte Ausfuehrung ein
    // (ein Doppeltipp innerhalb von 0,7 s zaehlt nicht als Tipp 2). Nur Seiten mit data-lx-leiste='an'; die Rizinus-Seite ('aus') springt wie bisher.
    if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {
      if (this.dataset.lxLeiste !== 'an') {
        this.#lxZurAuswahl();
        return;
      }
      if (!this.#lxBereit) {
        this.#lxZurAuswahl();
        this.#lxBereit = true;
        this.#lxBereitSeit = Date.now();
        this.#lxLabel();
        return;
      }
      if (Date.now() - this.#lxBereitSeit < 700) return;
    }
    this.#targetAddToCartButton.dataset.puppet = 'true';
    this.#targetAddToCartButton.click();
    const cartIcon = document.querySelector('.header-actions__cart-icon');

    if (this.refs.addToCartButton.dataset.added !== 'true') {
      this.refs.addToCartButton.dataset.added = 'true';
    }

    if (!cartIcon || !this.refs.addToCartButton || !this.refs.productImage) return;
    if (this.#resetTimeout) clearTimeout(this.#resetTimeout);

    const flyToCartElement = /** @type {FlyToCart} */ (document.createElement('fly-to-cart'));
    const sourceStyles = getComputedStyle(this.refs.productImage);

    flyToCartElement.classList.add('fly-to-cart--sticky');
    flyToCartElement.style.setProperty('background-image', `url(${this.refs.productImage.src})`);
    flyToCartElement.useSourceSize = 'true';
    flyToCartElement.source = this.refs.productImage;
    flyToCartElement.destination = cartIcon;

    document.body.appendChild(flyToCartElement);

    await onAnimationEnd([this.refs.addToCartButton, flyToCartElement]);
    this.#resetTimeout = setTimeout(() => {
      this.refs.addToCartButton.removeAttribute('data-added');
    }, 800);
  };

  /**
   * Handles variant update events
   * @param {CustomEvent} event - The variant update event
   */
  #handleVariantUpdate = (event) => {
    if (event.detail.data.productId !== this.dataset.productId) return;

    const variant = event.detail.resource;

    // Get the new sticky add to cart HTML from the server response
    const newStickyAddToCart = event.detail.data.html.querySelector('sticky-add-to-cart');
    if (!newStickyAddToCart) return;

    const newStickyBar = newStickyAddToCart.querySelector('[ref="stickyBar"]');
    if (!newStickyBar) return;

    // Store current visibility state before morphing
    const currentStuck = this.refs.stickyBar.getAttribute('data-stuck') || 'false';
    const variantAvailable = newStickyAddToCart.dataset.variantAvailable;

    // Morph the entire sticky bar content
    morph(this.refs.stickyBar, newStickyBar, { childrenOnly: true });

    // Restore visibility state after morphing
    this.refs.stickyBar.setAttribute('data-stuck', currentStuck);
    this.dataset.variantAvailable = variantAvailable;

    // Update the dataset attributes with new variant info
    if (variant && variant.id) {
      this.dataset.currentVariantId = variant.id;
    }

    // Re-cache the target add to cart button after morphing
    const productForm = this.#getProductForm();
    if (productForm) {
      this.#targetAddToCartButton = productForm.querySelector('[ref="addToCartButton"]');
    }

    if (variant == null) {
      this.#handleVariantUnavailable();
    }
    // Restore the current quantity display if needed
    this.#updateButtonText();
  };

  /**
   * Handles variant selected events
   * @param {CustomEvent} event - The variant selected event
   */
  #handleVariantSelected = (event) => {
    // The variant update event will follow and handle all updates via morph
    // We just update the dataset here for tracking
    // LX-KAUFLEISTE-0312: eigene Wahl merken (das Ereignis kommt nur aus dem Variantenwaehler); Rizinus-Seite: data-lx-leiste='aus' = altes Verhalten
    if (this.dataset.lxLeiste === 'an') {
      this.#lxGewaehlt = true;
      this.#lxLabel();
    }
    const variantId = event.detail.resource?.id;
    if (!variantId) return;
    this.dataset.currentVariantId = variantId;
  };

  /**
   * Updates the variant title based on selected options when the variant is unavailable
   */
  #handleVariantUnavailable = () => {
    this.dataset.currentVariantId = '';
    const variantTitleElement = this.querySelector('.sticky-add-to-cart__variant');
    const productId = this.dataset.productId;
    const variantPicker = document.querySelector(`variant-picker[data-product-id="${productId}"]`);
    if (!variantTitleElement || !variantPicker) return;

    const selectedOptions = Array.from(variantPicker.querySelectorAll('input:checked'))
      .map((option) => /** @type {HTMLInputElement} */ (option).value)
      .filter((value) => value !== '')
      .join(' / ');
    if (!selectedOptions) return;
    variantTitleElement.textContent = selectedOptions;
  };

  /**
   * Handles cart add complete (success or error) - resets puppet flag
   * @param {CustomEvent} _event - The cart event (unused)
   */
  #handleCartAddComplete = (_event) => {
    // Reset the puppet flag after cart operation
    if (this.#targetAddToCartButton) {
      this.#targetAddToCartButton.dataset.puppet = 'false';
    }
  };

  /**
   * Handles quantity selector update events
   * @param {QuantitySelectorUpdateEvent} event - The quantity update event
   */
  #handleQuantityUpdate = (event) => {
    // Only respond to product page quantity selector updates, not cart drawer
    if (event.detail.cartLine) return;

    this.#currentQuantity = event.detail.quantity;
    this.#updateButtonText();
  };

  /**
   * Shows the sticky bar with animation
   */
  #showStickyBar() {
    const { stickyBar } = this.refs;
    this.#isStuck = true;
    stickyBar.dataset.stuck = 'true';
    this.#lxLabel();
  }

  /**
   * LX-KAUFLEISTE-0312: «Auswaehlen» (CSS: data-lx-waehlen), solange der Tipp nur zur Auswahl springt; sonst der normale Knopftext.
   */
  #lxLabel() {
    if (this.dataset.lxLeiste !== 'an') return;
    const offen = this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt;
    this.dataset.lxWaehlen = offen && !this.#lxBereit ? 'true' : 'false';
    this.#lxBereitZeigen(offen && this.#lxBereit); /* LX-KAUFLEISTE-ZWEITER-TIPP-0712 */
  }

  /**
   * Hides the sticky bar with animation
   */
  #hideStickyBar() {
    const { stickyBar } = this.refs;
    this.#isStuck = false;
    stickyBar.dataset.stuck = 'false';
  }

  // Helper methods
  /**
   * LX-KAUFLEISTE-ZWEITER-TIPP-0712 (08.12.2026): nach dem ersten Tipp steht die angezeigte Ausfuehrung im Knopftext
   * («In den Warenkorb» + Ausfuehrung, CSS data-lx-bereit; die Zeichenkette liegt in der CSS-Variable --lx-sorte, dazu aria-label).
   * Der naechste Tipp legt genau diese Ausfuehrung ein. Rueckweg: ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs
   * @param {boolean} an
   */
  #lxBereitZeigen(an) {
    const knopf = this.refs.addToCartButton;
    if (!an) {
      /* nichts anlegen, solange der Zustand nie erreicht wurde: Normalseiten, Gewinnerseite und Editor-Produkte behalten ihr DOM unveraendert */
      if (this.hasAttribute('data-lx-bereit')) this.removeAttribute('data-lx-bereit');
      this.style.removeProperty('--lx-sorte');
      if (knopf && knopf.hasAttribute('data-lx-aria')) { knopf.removeAttribute('aria-label'); knopf.removeAttribute('data-lx-aria'); }
      return;
    }
    this.#lxStil();
    this.dataset.lxBereit = 'true';
    const sorte = (this.querySelector('.sticky-add-to-cart__variant')?.textContent || '').replace(/\s+/g, ' ').trim();
    this.style.setProperty('--lx-sorte', '"' + sorte.replace(/["\\]/g, ' ') + '"');
    if (knopf) {
      const fr = (document.documentElement.lang || '').toLowerCase().startsWith('fr');
      knopf.setAttribute('aria-label', (fr ? 'Ajouter au panier' : 'In den Warenkorb legen') + (sorte ? ': ' + sorte : ''));
      knopf.setAttribute('data-lx-aria', '1');
    }
  }

  /**
   * LX-KAUFLEISTE-ZWEITER-TIPP-0712: die Optik des Zustands «bereit» legt die Datei selbst an (eine Stelle, ein Rueckweg).
   */
  #lxStil() {
    if (document.getElementById('lx-kaufleiste-zweiter-tipp-0712')) return;
    const stil = document.createElement('style');
    stil.id = 'lx-kaufleiste-zweiter-tipp-0712';
    stil.textContent = "/* LX-KAUFLEISTE-ZWEITER-TIPP-0712 (08.12.2026): Zustand «bereit» = der erste Tipp ist erfolgt, der naechste legt die angezeigte Ausfuehrung ein. Nur Handy, nur data-lx-leiste='an'. Rueckweg: ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs */\n@media screen and (max-width: 749px) {\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .sticky-add-to-cart__info { display: none; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .sticky-add-to-cart__bar { gap: 12px; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .sticky-add-to-cart__button { width: auto; flex: 1 1 auto; min-width: 0; height: auto; min-height: 52px; padding: 6px 14px; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-icon { display: none; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text { min-width: 0; max-width: 100%; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text__content { position: static; width: auto; height: auto; margin: 0; padding: 0; overflow: hidden; clip: auto; display: flex; flex-direction: column; align-items: center; min-width: 0; max-width: 100%; line-height: 1.25; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text__content > span { display: none !important; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text__content::before { content: 'In den Warenkorb'; font-weight: 600; white-space: nowrap; }\n  :lang(fr) sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text__content::before { content: 'Ajouter au panier'; }\n  sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true'] .add-to-cart-text__content::after { content: var(--lx-sorte); font-size: 11px; font-weight: 400; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }\n}";
    document.head.appendChild(stil);
  }

  /**
   * LX-KAUFLEISTE-0312b (03.12.2026 spaet, Gegenprobe im echten Browser): «Auswaehlen» fuehrt zur AUSWAHL selbst.
   * GEMESSEN 390x844: der alte Sprung (Kaufknopf-Block, block:'center') liess die Auswahl komplett ausser Sicht
   * (LED-Picker 0 von 720 px, Cardigan Farbe 0 von 221 px, Groesse 0 von 135 px; ~677 px zwischen Auswahl und Kaufknopf).
   * Jetzt: Oberkante der Variantenwahl knapp unter die Kopfleiste (falls sie klebt), sonst 12 px unter den Rand.
   * Ohne Variantenwahl im DOM bleibt der alte Sprung. Rueckweg: Sicherung theme_backup/assets__sticky-add-to-cart.js.vor-auswahl-0312.
   */
  #lxZurAuswahl() {
    const bereich = this.#buyButtonsBlock?.closest('.shopify-section') ?? document;
    const picker = bereich.querySelector('variant-picker');
    if (!picker) {
      this.#buyButtonsBlock?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    let oben = 12;
    const kopf = document.querySelector('header-component, header');
    if (kopf) {
      const stil = getComputedStyle(kopf);
      const r = kopf.getBoundingClientRect();
      /* Hoehe der klebenden Kopfleiste (nicht r.bottom: oben auf der Seite zaehlt die wegscrollende Ankuendigungsleiste mit) */
      if ((stil.position === 'sticky' || stil.position === 'fixed') && r.height > 0 && r.height < 200) oben = Math.round(r.height) + 12;
    }
    const ziel = picker.getBoundingClientRect().top + window.scrollY - oben;
    window.scrollTo({ top: Math.max(0, Math.round(ziel)), behavior: 'smooth' });
  }

  /**
   * LuxeStyle: hat das Produkt eine echte Auswahl (mehr als eine Variante)?
   * @returns {boolean}
   */
  #hatAuswahl() {
    const bereich = this.#buyButtonsBlock?.closest('.shopify-section') ?? document;
    const picker = bereich.querySelector('variant-picker');
    if (!picker) return false;
    return picker.querySelectorAll('input[type="radio"], option').length > 1;
  }

  /**
   * Gets the product form element
   * @returns {HTMLElement | null}
   */
  #getProductForm() {
    const productId = this.dataset.productId;
    if (!productId) return null;

    const sectionElement = this.closest('.shopify-section');
    if (!sectionElement) return null;

    const sectionId = sectionElement.id.replace('shopify-section-', '');
    return document.querySelector(
      `#shopify-section-${sectionId} product-form-component[data-product-id="${productId}"]`
    );
  }

  /**
   * Gets the initial quantity from the data attribute
   */
  #getInitialQuantity() {
    this.#currentQuantity = parseInt(this.dataset.initialQuantity || '1') || 1;
    this.#updateButtonText();
  }

  /**
   * Updates the button text to include quantity
   */
  #updateButtonText() {
    const { addToCartButton, quantityDisplay, quantityNumber } = this.refs;

    const available = !addToCartButton.disabled;

    // Update the quantity number
    quantityNumber.textContent = this.#currentQuantity.toString();

    // Show/hide the quantity display based on availability and quantity
    if (available && this.#currentQuantity > 1) {
      quantityDisplay.style.display = 'inline';
    } else {
      quantityDisplay.style.display = 'none';
    }
  }
}

if (!customElements.get('sticky-add-to-cart')) {
  customElements.define('sticky-add-to-cart', StickyAddToCartComponent);
}
