"Tabbed Navigation"

const tabs = document.querySelectorAll(".tab");
const contents = document.querySelectorAll(".tab-content");

tabs.forEach(tab => {

    tab.addEventListener("click", () => {

        const target = tab.dataset.tab;

        /* Remove active from tabs */

        tabs.forEach(item => {
            item.classList.remove("active");
        });

        /* Add active to clicked tab */

        tab.classList.add("active");

        /* Hide all content */

        contents.forEach(content => {
            content.classList.remove("active");
        });

        /* Show selected content */

        const selectedContent =
            document.getElementById(target);

        if (selectedContent) {
            selectedContent.classList.add("active");
        }

    });

});
