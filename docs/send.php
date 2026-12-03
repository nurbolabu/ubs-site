<?php
/**
 * UBS — form handler for hoster.kz.
 * Receives the request forms and e-mails them to MAIL_TO (info@ubsystem.kz).
 * Sending: PHP mail() of the hosting by default. If letters do not arrive, write the
 * password of the info@ubsystem.kz mailbox into SMTP_PASS — the script then sends
 * through the hosting's mail server with authorisation (more reliable, less spam).
 * Answers JSON: {"ok":true} / {"ok":false,"error":"..."}
 */
declare(strict_types=1);

const MAIL_TO   = 'info@ubsystem.kz';          // general requests
// Contacts page: each employee card sends to its own address (key comes from the form)
const RECIPIENTS = [
    'samer'    => 'samer@ubsystem.kz',
    'yevgeniy' => 'yevgeniyz@ubsystem.kz',
    'olesya'   => 'olesya@ubsystem.kz',
    'nelya'    => 'nelya@ubsystem.kz',
    'anatoliy' => 'anatoliy@ubsystem.kz',
    'irina'    => 'irina@ubsystem.kz',
];
const MAIL_FROM = 'info@ubsystem.kz';          // must be a real mailbox of ubsystem.kz on the same hosting
const SITE_NAME = 'UBS website';

// Optional SMTP (leave SMTP_PASS empty to use mail()).
// hoster.kz: SSL needs the hosting server name, not mail.ubsystem.kz — it is in the browser
// address bar when you are in Plesk, e.g. pkz22.hoster.kz (yours may differ)
const SMTP_HOST = 'pkz22.hoster.kz';
const SMTP_PORT = 465;                         // SSL
const SMTP_USER = 'info@ubsystem.kz';
const SMTP_PASS = '';

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function reply(bool $ok, string $error = ''): void {
    http_response_code($ok ? 200 : 400);
    echo json_encode($ok ? ['ok' => true] : ['ok' => false, 'error' => $error], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    reply(false, 'method');
}
// honeypot: bots fill the hidden "website" field
if (!empty($_POST['website'])) {
    reply(true);
}
// simple rate limit: one message per 20 seconds per visitor
@session_start();
if (isset($_SESSION['ubs_last']) && time() - $_SESSION['ubs_last'] < 20) {
    reply(false, 'too_fast');
}

function field(string $name, int $max = 200): string {
    $v = isset($_POST[$name]) ? trim((string)$_POST[$name]) : '';
    $v = str_replace(["\r", "\n"], ' ', $v);
    $v = strip_tags($v);
    return function_exists('mb_substr') ? mb_substr($v, 0, $max, 'UTF-8') : substr($v, 0, $max);
}

$name    = field('name', 120);
$email   = field('email', 160);
$phone   = field('phone', 40);
$company = field('company', 160);
$page    = field('page', 300);
$lang    = field('lang', 5);
$toKey   = field('to', 20);
// only known keys: the address itself never comes from the browser
$mailTo  = RECIPIENTS[$toKey] ?? MAIL_TO;

if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    reply(false, 'email');
}
if ($name === '' && $company === '') {
    reply(false, 'name');
}

$rows = [
    'To'      => $mailTo,
    'Name'    => $name,
    'Company' => $company,
    'E-mail'  => $email,
    'Phone'   => $phone,
    'Page'    => $page,
    'Language'=> $lang,
    'Date'    => date('Y-m-d H:i'),
    'IP'      => $_SERVER['REMOTE_ADDR'] ?? '',
];
$body = '';
foreach ($rows as $k => $v) {
    if ($v !== '') {
        $body .= $k . ': ' . $v . "\n";
    }
}

$subject = '=?UTF-8?B?' . base64_encode('Заявка с сайта UBS / Request from website') . '?=';
$headers = implode("\r\n", [
    'From: ' . '=?UTF-8?B?' . base64_encode(SITE_NAME) . '?= <' . MAIL_FROM . '>',
    'Reply-To: ' . $email,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
]);

/** Minimal SMTP client (SSL + AUTH LOGIN), used only when SMTP_PASS is filled in. */
function smtp_send(string $to, string $subject, string $body, string $headers): bool {
    $fp = @stream_socket_client('ssl://' . SMTP_HOST . ':' . SMTP_PORT, $errno, $errstr, 15);
    if (!$fp) {
        return false;
    }
    stream_set_timeout($fp, 15);
    $read = function () use ($fp): string {
        $data = '';
        while (($line = fgets($fp, 515)) !== false) {
            $data .= $line;
            if (strlen($line) < 4 || $line[3] === ' ') {
                break;
            }
        }
        return $data;
    };
    $cmd = function (string $c, string $expect) use ($fp, $read): bool {
        if ($c !== '') {
            fwrite($fp, $c . "\r\n");
        }
        return strncmp($read(), $expect, 3) === 0;
    };
    $host = $_SERVER['SERVER_NAME'] ?? 'localhost';
    $ok = $cmd('', '220') && $cmd('EHLO ' . $host, '250') && $cmd('AUTH LOGIN', '334')
        && $cmd(base64_encode(SMTP_USER), '334') && $cmd(base64_encode(SMTP_PASS), '235')
        && $cmd('MAIL FROM:<' . MAIL_FROM . '>', '250') && $cmd('RCPT TO:<' . $to . '>', '250')
        && $cmd('DATA', '354');
    if ($ok) {
        $msg = 'To: <' . $to . ">\r\n" . 'Subject: ' . $subject . "\r\n" . 'Date: ' . date('r') . "\r\n"
            . $headers . "\r\n\r\n" . str_replace("\n.", "\n..", str_replace("\n", "\r\n", $body));
        $ok = $cmd($msg . "\r\n.", '250');
    }
    $cmd('QUIT', '221');
    fclose($fp);
    return $ok;
}

$sent = SMTP_PASS !== ''
    ? smtp_send($mailTo, $subject, $body, $headers)
    : @mail($mailTo, $subject, $body, $headers, '-f' . MAIL_FROM);
if (!$sent) {
    reply(false, 'mail');
}
$_SESSION['ubs_last'] = time();
reply(true);
