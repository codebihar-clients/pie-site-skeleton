# Pie.host website

This is a Pie.host website: a normal Laravel app whose pages come from your site document, rendered by [pie-site-runtime](https://github.com/codebihar-clients/pie-site-runtime).

- Edit pages, text, images and the theme in the Pie.host editor or with AI. Those changes don't touch this repo.
- Add your own backend here as in any Laravel app: routes in `routes/web.php` or `routes/api.php`, controllers, models, Composer and npm packages. Your routes take priority over pages.
- Add custom sections in `resources/sections/<type>/` (`section.json` plus `view.blade.php`), they show up in the editor.
- Every push to `main` deploys your site.

To run it locally: `composer install`, `cp .env.example .env`, `php artisan key:generate`, put a site document at `storage/app/site-document.json`, then `php artisan serve`.

`templates/` holds the starter documents Pie.host offers when a site is created. They are generated: edit `tools/catalog.py` / `tools/catalog_more.py`, run `python3 tools/generate_templates.py`, then refresh previews.
