<?php
/**
 * House of Prominance – "Request a visit" form handler.
 * Add via the "Code Snippets" plugin (recommended) or your child theme's functions.php
 * (if using Code Snippets, paste everything BELOW this comment block, without the opening <?php).
 */
add_action('wp_ajax_nopriv_hop_visit_request', 'hop_visit_request');
add_action('wp_ajax_hop_visit_request', 'hop_visit_request');

function hop_visit_request() {
    $to = 'hop@prominance.com';                       // <- where enquiries are sent

    if (!empty($_POST['website'])) wp_send_json_success();   // honeypot: silently drop bots

    $ip  = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '';
    $key = 'hop_rl_' . md5($ip);
    if (get_transient($key)) wp_send_json_error('Too many requests', 429);   // 1 request / 30s / IP

    $name  = sanitize_text_field(wp_unslash($_POST['name'] ?? ''));
    $phone = sanitize_text_field(wp_unslash($_POST['phone'] ?? ''));
    // Indian mobile -> "+91XXXXXXXXXX" (10 digits, leading 0, 91 or +91 prefix accepted); '' if invalid
    $t = preg_replace('/[\s\-().]/', '', $phone);
    $d = preg_replace('/\D/', '', $t);
    $phone = '';
    if (preg_match('/^\+?\d+$/', $t)) {
        if ($t[0] === '+')                                            $phone = (strlen($d) === 12 && strpos($d, '91') === 0) ? '+' . $d : '';
        else {
            if (strpos($d, '00') === 0) $d = substr($d, 2);
            if (strlen($d) === 10)                                    $phone = '+91' . $d;
            elseif (strlen($d) === 11 && $d[0] === '0')               $phone = '+91' . substr($d, 1);
            elseif (strlen($d) === 12 && strpos($d, '91') === 0)      $phone = '+' . $d;
        }
    }
    $email = sanitize_email(wp_unslash($_POST['email'] ?? ''));
    $coll  = sanitize_text_field(wp_unslash($_POST['collection'] ?? ''));
    $page  = esc_url_raw(wp_unslash($_POST['page'] ?? ''));

    if (strlen($name) < 2 || $phone === '' || !is_email($email)) {
        wp_send_json_error('Invalid details', 400);
    }

    $body  = "New visit request - House of Prominance Delhi\n\n";
    $body .= "Name: $name\nPhone: $phone\nEmail: $email\n";
    $body .= 'Collection: ' . ($coll ?: 'Not specified') . "\nPage: $page\n";

    $sent = wp_mail($to, 'Visit request: ' . $name, $body, array('Reply-To: ' . $name . ' <' . $email . '>'));
    if (!$sent) wp_send_json_error('Mail failed', 500);

    set_transient($key, 1, 30);
    wp_send_json_success();
}
