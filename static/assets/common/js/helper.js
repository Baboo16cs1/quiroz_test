$(window).on('load', function () { 
    // Add to cart function
    $('.addToCart').on('click', function (e) {
        e.preventDefault();
        var id = $(this).data('id');
        var url = $(this).data('url');
        $.ajax({
            type: 'POST',
            url: url,
            headers: {
                'X-CSRFToken': $('meta[name="csrf-token"]').attr('content')
            },
            data: {
                product_id: id,
                url: url
            },
            dataType: 'json',
            success: function(response){
                if(response.status == 1){
                    toastr.success(response.message);
                    
                }else{
                    toastr.error(response.message);
                }
            }
        });
    });
    // Remove from cart function
    $('.removeFromCart').on('click', function (e) {
        e.preventDefault();
        var id = $(this).data('id');
        var url = $(this).data('url');
        $.ajax({
            type: 'POST',
            url: url,
            headers: {
                'X-CSRFToken': $('meta[name="csrf-token"]').attr('content')
            },
            data: {
                product_id: id,
                url: url
            },
            dataType: 'json',
            success: function(response){
                if(response.status == 1){
                    toastr.success(response.message);
                    setTimeout(() => {
                        window.location.reload();
                    }, 1500);
                }else{
                    toastr.error(response.message);
                }
            }
        });
    });
    // Update cart function
    $('.updateCart').on('click', function (e) {
        e.preventDefault();
        var id = $(this).data('id');
        var url = $(this).data('url');
        var qty = $('#qty_'+id).val();
        $.ajax({
            type: 'POST',
            url: url,
            headers: {
                'X-CSRFToken': $('meta[name="csrf-token"]').attr('content')
            },
            data: {
                product_id: id,
                quantity: qty
            },
            dataType: 'json',
            success: function(response){
                if(response.status == 1){
                    toastr.success(response.message);
                    setTimeout(() => {
                        window.location.reload();
                    }, 1500);
                }else{
                    toastr.error(response.message);
                }
            }
        });
    });
});
