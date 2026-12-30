// Chrome remote-debugging pipe: no network listener or browser dependencies.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {once} from 'node:events';

const profile = mkdtempSync(join(tmpdir(), 'docker-course-chrome-'));
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    ['--headless', '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
        '--disable-component-update', '--user-data-dir=' + profile, 'about:blank'],
    {stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe']});
const closed = once(chrome, 'close');
let id = 0, buffer = '', sessionId;
const pending = new Map();
chrome.stdio[4].setEncoding('utf8');
chrome.stdio[4].on('data', chunk => {
    buffer += chunk;
    let end;
    while ((end = buffer.indexOf('\0')) >= 0) {
        const msg = JSON.parse(buffer.slice(0, end));
        buffer = buffer.slice(end + 1);
        pending.get(msg.id)?.(msg);
        pending.delete(msg.id);
    }
});
function send(method, params = {}) {
    return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(Error('Chrome timed out: ' + method)), 8000);
        pending.set(++id, msg => {
            clearTimeout(timer);
            if (msg.error) reject(Error(JSON.stringify(msg.error)));
            else resolve(msg.result);
        });
        chrome.stdio[3].write(JSON.stringify({id, method, params, sessionId}) + '\0');
    });
}
async function evaluate(expression) {
    const {result, exceptionDetails} = await send('Runtime.evaluate', {expression, returnByValue: true});
    assert.equal(exceptionDetails, undefined, result.description);
    return result.value;
}
async function loaded(action, params) {
    await evaluate('window.testBeforeNavigation = true');
    await send(action, params);
    for (let i = 0; i < 100; i++) {
        if (await evaluate('!window.testBeforeNavigation && document.readyState === "complete" && document.getElementById("notebook")?.hidden === false')) return;
        await new Promise(resolve => setTimeout(resolve, 50));
    }
    assert.fail('Course did not initialize');
}
const select = (name, value) => evaluate(`(() => {
    const element = document.getElementById(${JSON.stringify(name)});
    element.value = ${JSON.stringify(value)};
    element.dispatchEvent(new Event('change'));
})()`);
const url = new URL('../index.html#DK08-lab', import.meta.url).href;
try {
    const {targetId} = await send('Target.createTarget', {url: 'about:blank'});
    ({sessionId} = await send('Target.attachToTarget', {targetId, flatten: true}));
    for (const width of [1440, 390]) {
        await send('Emulation.setDeviceMetricsOverride', {width, height: 850, deviceScaleFactor: 1, mobile: false});
        await loaded('Page.navigate', {url: url.replace('#', '?' + width + '#')});
        await evaluate('localStorage.clear()');
        await loaded('Page.reload');
        assert.equal(await evaluate('location.hash'), '#DK08-lab');
        assert.equal(await evaluate('document.getElementById("contents").open'), width > 760);
        if (width === 390) {
            await evaluate('document.querySelector("#contents summary").focus()');
            for (const type of ['keyDown', 'keyUp']) {
                await send('Input.dispatchKeyEvent', {type, key: ' ', code: 'Space', windowsVirtualKeyCode: 32});
            }
            assert.equal(await evaluate('document.getElementById("contents").open'), true);
        }
        const backup = {version: 1, theme: 'dark', lessons: Object.fromEntries(
            Array.from({length: 8}, (_, i) => ['DK0' + (i + 1), {complete: true, notes: 'prior', lab: 'simulated'}]))};
        await evaluate(`document.getElementById('backup').value = ${JSON.stringify(JSON.stringify(backup))};
            document.getElementById('import').click()`);
        assert.equal(await evaluate('document.documentElement.dataset.theme'), 'dark');
        await select('week', '2');
        assert.equal(await evaluate('document.querySelector("#resume").hash'), '#DK09-lab');
        assert.equal(await evaluate('document.querySelector("#DK08 nav [data-route=full] a[href$=DK09]").textContent'), 'Next: DK09 →');
        await select('route', 'intensive');
        assert.equal(await evaluate('document.querySelector("#intensive-menu a[href$=DK09]") === null'), true);
        await loaded('Page.reload');
        assert.equal(await evaluate('document.querySelector("#resume").hash'), '#DK10-lab');
        assert.equal(await evaluate('document.querySelector("#DK08 nav [data-route=intensive]:not([hidden]) a[href$=DK10]").hash'), '#DK10');
        await select('record', 'DK08');
        assert.equal(await evaluate('document.getElementById("notes").value'), 'prior');
        await evaluate('document.getElementById("theme-toggle").click()');
        assert.equal(await evaluate('document.documentElement.dataset.theme'), 'light');
        await evaluate('document.getElementById("export").click()');
        const exported = JSON.parse(await evaluate('document.getElementById("backup").value'));
        assert.deepEqual(exported.lessons, backup.lessons);
        await select('route', 'full');
        assert.equal(await evaluate('document.querySelector("#resume").hash'), '#DK09-lab');
        assert.equal(await evaluate('document.querySelector("#course-menu [data-route=full]:not([hidden]) a[href$=DK09]") !== null'), true);
        assert.equal(await evaluate('document.documentElement.scrollWidth <= innerWidth'), true);
        console.log(`Chrome file:// ${width}px: routes, reload, backup, theme and layout passed`);
    }
} finally {
    chrome.kill();
    await closed;
    rmSync(profile, {recursive: true, force: true});
}
