/**! 
 * @module LanguageManager
 * @author He-STALIN
 * @version 1.3.0
 */

export type LocaleData = Record<string, string>;

export interface LocaleManagerOptions {
    defaultLocale: string;
    fallbackLocale?: string;
    path: string;
}

/**
 * Class of custom error 
 */
class LocaleLoadError extends Error {
    constructor(message: string) {
        super(message);
        this.name = 'LocaleLoadError';
        Object.setPrototypeOf(this, LocaleLoadError.prototype);
    }
}


class LocaleManager {
    /** Where locale files */
    path: string
    /** current locale code */
    private currentLocale: string;
    /** Locale code for fallback */
    private fallbackLocale: string = 'en';
    /** Map of translation couple */
    private translations: Map<string, LocaleData> = new Map();

    /**
     * Create instance of this manager
     * @param options - parameters of {@link LocaleManagerOptions}
     */
    constructor(options: LocaleManagerOptions) {
        this.path = options.path;
        this.currentLocale = options.defaultLocale;
        if (options.fallbackLocale) this.fallbackLocale = options.fallbackLocale;
    }

    /**
     * Load locale file from server path
     * @param {string?} Locale - locale code
     * @throws {LocaleLoadError; Error} if can't load locale or something went wrong
     * @async
     */
    async loadLocale(Locale?: string): Promise<void> {
        if (Locale !== undefined) this.currentLocale = Locale;
        if (Locale && this.translations.has(Locale)) return;

        try {
            const response = await fetch(`${this.path}/${this.currentLocale}.json`);
            if (!response.ok) throw new LocaleLoadError(`Locale ${this.currentLocale} not found`);

            const data: LocaleData = await response.json();
            this.translations.set(this.currentLocale, data);
            console.info(`Locale ${this.currentLocale} successfuly loaded`);
        } catch (err) {
            console.error(`Failed to load locale ${this.currentLocale}: ${String(err)}`);

            if (this.fallbackLocale) {
                await this.loadLocale(this.fallbackLocale);
            }
        }
    }

    /**
     * Rechange locale and update all translate on page
     * @param Locale - locale code
     * @async
     */
    async setLocale(Locale: string): Promise<void> {
        await this.loadLocale(Locale);
        this.apply(); // update all elements
    }

    /**
     * Return translate from locale by key
     * @param key - key of the locale
     * @returns translate if locales have this key else key
     */
    translate(key: string): string {
        const data = this.translations.get(this.currentLocale);

        if (data && (key in data)) {
            let t = data[key];

            return t;
        }

        const fallback = this.translations.get(this.fallbackLocale);
        if(fallback && (key in fallback)) return fallback[key];

        return key;
    }

    apply(): void {
        let counter: number = 0;
        document.querySelectorAll('[data-i18n]').forEach(el => {
            const key = el.getAttribute('data-i18n');
            if (key) {
                el.textContent = this.translate(key);
                counter++;
            } 
        });

        document.querySelectorAll('[data-i18n-title]').forEach(el => {
            const key = el.getAttribute('data-i18n-title');
            if (key) {
                el.setAttribute('title', this.translate(key));
                counter++;
            }
        });

        document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
            const key = el.getAttribute('data-i18n-placeholder');
            if (key) {
                el.setAttribute('placeholder', this.translate(key));
                counter++;
            }
        });
        console.log(`Updated ${counter} elements.`);
    }
}

export { LocaleManager, LocaleLoadError }