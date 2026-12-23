document.addEventListener('DOMContentLoaded', function () {
    // --- 1. Reusable Delete Confirmation Modal ---
    const modal = document.getElementById('deleteConfirmModal');
    const modalTitle = document.getElementById('deleteModalTitle');
    const itemName = document.getElementById('deleteItemName');
    const deleteForm = document.getElementById('deleteConfirmForm');
    const confirmSubmitBtn = document.getElementById('confirmDeleteSubmitBtn');
    const cancelBtn = document.getElementById('cancelDeleteBtn');

    if (modal) {
        const closeModal = () => {
            modal.classList.remove('active');
            if (deleteForm) deleteForm.action = '';
        };

        // Single delegated listener handles Subject, Arm, Class, etc.
        document.addEventListener('click', function (e) {
            const btn = e.target.closest('.delete-item-btn');
            if (!btn) return;

            const type = btn.dataset.type || 'Item';

            if (modalTitle) modalTitle.textContent = `Delete ${type}?`;
            if (itemName) itemName.textContent = btn.dataset.name || '';
            if (confirmSubmitBtn) confirmSubmitBtn.textContent = `Delete ${type}`;
            if (deleteForm) deleteForm.action = btn.dataset.deleteUrl || '';

            modal.classList.add('active');
        });

        cancelBtn?.addEventListener('click', closeModal);

        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && modal.classList.contains('active')) {
                closeModal();
            }
        });
    }

    // --- 2. Reusable Dynamic Table Setup ---
    function setupDynamicTable({ tableSelector, addBtnSelector, getRowHTML }) {
        const table = document.querySelector(tableSelector);
        const addBtn = document.querySelector(addBtnSelector);

        if (!table || !addBtn) return;
        
        const container = table.querySelector('tbody') || table;

        addBtn.addEventListener('click', function () {
            table.querySelector('#emptyMessage')?.remove();
            const row = document.createElement('tr');
            row.innerHTML = getRowHTML(table);
            container.appendChild(row);

            row.querySelector('input[type="text"]')?.focus();
        });

        // Removes newly added unsaved rows immediately
        container.addEventListener('click', function (e) {
            const deleteBtn = e.target.closest('.delete-row-btn');
            if (deleteBtn) {
                deleteBtn.closest('tr')?.remove();
            }
        });
    }

    const iconUrl = typeof deleteIconUrl !== 'undefined' ? deleteIconUrl : '';

    // Initialize Subject Table
    setupDynamicTable({
        tableSelector: '.subject-table',
        addBtnSelector: '#addSubjectRowBtn',
        getRowHTML: () => `
            <td data-label="Name">
                <input type="hidden" name="subject_id[]" value="">
                <input type="text" name="subject_name[]" class="custom-input" placeholder="Enter subject name" required>
            </td>
            <td data-label="Short Name">
                <input type="text" name="subject_short_name[]" class="custom-input" placeholder="Enter short name" required>
            </td>
            <td data-label="Action">
                <button type="button" class="delete-row-btn" title="Remove Subject">
                    <img src="${iconUrl}" alt="Remove" width="16" height="16">
                </button>
            </td>
        `
    });

    // Initialize Arm Table
    setupDynamicTable({
        tableSelector: '.ArmTable',
        addBtnSelector: '#addArmRowBtn',
        getRowHTML: () => `
            <td data-label="Name">
                <input type="hidden" name="arm_id[]" value="">
                <input type="text" name="arm_name[]" class="custom-input" placeholder="Enter Arm name" required>
            </td>
            <td data-label="Action">
                <button type="button" class="delete-row-btn" title="Remove Arm">
                    <img src="${iconUrl}" alt="Remove" width="16" height="16">
                </button>
            </td>
        `
    });

    // Initialize Class Table
    setupDynamicTable({
        tableSelector: '.ClassTable',
        addBtnSelector: '#addClassRowBtn',
        getRowHTML: () => {
            const options = typeof schoolArmsOptions !== 'undefined' ? schoolArmsOptions : '';
            return `
                <td data-label="Name">
                    <input type="hidden" name="class_id[]" value="">
                    <input type="text" name="class_name[]" class="custom-input" placeholder="Enter Class name" required>
                </td>
                <td data-label="Arm">
                    <select name="school_form[]" class="custom-input" required>
                        ${options}
                    </select>
                </td>
                <td data-label="Action">
                    <button type="button" class="delete-row-btn" title="Remove Class">
                        <img src="${iconUrl}" alt="Remove" width="16" height="16">
                    </button>
                </td>
            `;
        }
    });



    // Initialize Allocation Table
    setupDynamicTable({
        tableSelector: '.allocation-table',
        addBtnSelector: '#addAllocationRowBtn',
        getRowHTML: () => {
            const subjectsHtml = typeof subjectOptions !== 'undefined' ? subjectOptions : '<option value="">Select Subject</option>';
            const classesHtml = typeof classOptions !== 'undefined' ? classOptions : '<option value="">Select Class</option>';
            const icon = typeof deleteIconUrl !== 'undefined' ? deleteIconUrl : '';

            return `
                <td data-label="Subject">
                    <input type="hidden" name="allocation_ids" value="">
                    <select name="subject_ids" class="custom-input" required>
                        ${subjectsHtml}
                    </select>
                </td>
                <td data-label="Class">
                    <select name="class_ids" class="custom-input" required>
                        ${classesHtml}
                    </select>
                </td>
                <td data-label="Action">
                    <button type="button" class="delete-row-btn" title="Remove Allocation">
                        <img src="${iconUrl}" alt="Remove" width="16" height="16">
                    </button>
                </td>
            `;
        }
    });


    // Initialize Registration Table
    setupDynamicTable({
        tableSelector: '.subject-registration-table',
        addBtnSelector: '#addRegistrationRowBtn',
        getRowHTML: () => {
            const subjectsHtml = typeof subjectOptions !== 'undefined' ? subjectOptions : '<option value="">Select Subject</option>';
            const icon = typeof deleteIconUrl !== 'undefined' ? deleteIconUrl : '';

            return `
                <td data-label="Subject">
                    <input type="hidden" name="registration_ids" value="">
                    <select name="subject_ids" class="custom-input" required>
                        ${subjectsHtml}
                    </select>
                </td>
                <td data-label="Action">
                    <button type="button" class="delete-row-btn" title="Remove Registration">
                        <img src="${iconUrl}" alt="Remove" width="16" height="16">
                    </button>
                </td>
            `;
        }
    });


    // Initialize AssesmentType Table
    setupDynamicTable({
        tableSelector: '.assessment-type-table',
        addBtnSelector: '#add-assessment-type-btn',
        getRowHTML: () => {
            // const subjectsHtml = typeof subjectOptions !== 'undefined' ? subjectOptions : '<option value="">Select Subject</option>';
            // const classesHtml = typeof classOptions !== 'undefined' ? classOptions : '<option value="">Select Class</option>';
            const icon = typeof deleteIconUrl !== 'undefined' ? deleteIconUrl : '';

            return `
                <td data-label="Name">
                    <input type="hidden" name="assessment_id[]" value="">
                    <input type="text" name="assessment_name[]" class="custom-input" placeholder="Enter Assessment Type e.g 1ST CA" required>
                </td>
                <td data-label="Short Name">
                    <input type="number" name="assessment_weight[]" class="custom-input" placeholder="Enter Weight e.g 20" required>
                </td>
                <td data-label="Action">
                    <button type="button" class="delete-row-btn" title="Remove Allocation">
                        <img src="${icon}" alt="Remove" width="16" height="16">
                    </button>
                </td>
            `;
        }
    });



});

