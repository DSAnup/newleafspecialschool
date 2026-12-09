class GenericAjaxTable {

    constructor(options = {}) {

        this.enabled = options.enabled || false;

        if (!this.enabled) return;

        this.url = options.url || window.location.pathname;

        this.searchInput = document.querySelector(options.searchInput);

        this.tableBody = document.querySelector(options.tableBody);

        this.form = document.querySelector(options.form);

        this.delay = options.delay || 300;

        this.timer = null;

        this.init();
    }

    init() {

        if (!this.searchInput || !this.tableBody) return;

        // Search
        this.searchInput.addEventListener('keyup', () => {

            clearTimeout(this.timer);

            this.timer = setTimeout(() => {
                this.fetchData();
            }, this.delay);

        });

        // Select filters
        if (this.form) {

            this.form.querySelectorAll('select').forEach(el => {

                el.addEventListener('change', () => {
                    this.fetchData();
                });

            });

        }

    }

    async fetchData() {

        const params = new URLSearchParams();

        if (this.form) {

            const formData = new FormData(this.form);

            formData.forEach((value, key) => {
                params.append(key, value);
            });

        }

        try {

            const response = await fetch(
                `${this.url}?${params.toString()}`,
                {
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                }
            );

            const data = await response.json();

            this.tableBody.innerHTML = data.html;

        } catch (error) {

            console.error(error);

        }

    }

}