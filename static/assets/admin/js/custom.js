$(document).ready(function () {
    function toggleFields($row) {
        const selectedType = $row.find('[id$="-type"]').val();

        // Hide all optional fields in this row
        $row.find('.field-text_editor, .field-textarea, .field-image, .field-video_url, .field-file').hide();

        // Show the one that matches
        if (selectedType === 'text_editor') {
            $row.find('.field-text_editor').show();
        } else if (selectedType === 'image') {
            $row.find('.field-image').show();
        } else if (selectedType === 'video') {
            $row.find('.field-video_url').show();
        } else if (selectedType === 'file') {
            $row.find('.field-file').show();
        } else if (selectedType === 'textarea') {
            $row.find('.field-textarea').show();
        }
    }

    // Run on page load for all inline rows
    $('.dynamic-components').each(function () {
        toggleFields($(this));
    });

    // Run on change of type field
    $(document).on('change', '[id$="-type"]', function () {
        const $row = $(this).closest('.dynamic-components');
        toggleFields($row);
    });

    // Handle newly added inline rows dynamically
    $(document).on('formset:added', function (event, $row) {
        toggleFields($row);
    });
});


// SHOW INQUIRY POPUP SCRIPT
function showInquiryPopup(event, url) {
    event.preventDefault();
    fetch(url)
        .then(response => response.text())
        .then(html => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, 'text/html');
            const modalElement = doc.querySelector('.modal');
            document.body.appendChild(modalElement);

            const modal = new bootstrap.Modal(modalElement);
            modal.show();

            // Cleanup after modal is closed
            modalElement.addEventListener('hidden.bs.modal', function() {
                document.body.removeChild(modalElement);
            });
        });
}

// CHANGE INQUIRY STATUS TO READ UPON CLOSING THE INQUIRY POPUP
function changeInquiryStatus(inquiry_id, url) {
    $.ajax({
        url: url,
        type: 'POST',
        headers: {
            'X-CSRFToken': $('meta[name="csrf-token"]').attr('content')
        },
        data: {
            inquiry_id: inquiry_id,
        },
            success: function (response) { 
                window.location.reload();
            }
    });
}