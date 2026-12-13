type RemotePackage = { id: string; revision: number }
declare function u89Encode(source: unknown, resources: unknown): Promise<{blob: Blob}>
declare function u89Decode(file: File): Promise<unknown>
declare const state: {packages: {id: string}[]; resources: unknown}

function attachPackageSync(root: HTMLElement, local: HTMLSelectElement, input: HTMLInputElement, status: HTMLElement) {
    const panel = document.createElement('details')
    const title = document.createElement('summary')
    title.textContent = '服务器版本'
    const token = document.createElement('input')
    token.type = 'password'
    token.placeholder = '服务器访问令牌'
    token.setAttribute('aria-label', token.placeholder)
    const remote = document.createElement('select')
    remote.setAttribute('aria-label', '服务器上的知识包')
    let versions: RemotePackage[] | undefined
    let busy = false
    async function request(path: string, init: RequestInit = {}) {
        if (!window.isSecureContext) throw Error('请使用 HTTPS 或本机地址')
        if (!token.value) throw Error('请输入访问令牌')
        const response = await fetch('/v1/packages' + path, {
            ...init, cache: 'no-store', credentials: 'omit', redirect: 'error',
            headers: {...init.headers, Authorization: 'Bearer ' + token.value}
        })
        if (!response.ok) throw Error(response.status === 409 ? '远端已更新，请刷新并核对版本' : '请求失败 HTTP ' + response.status)
        return response
    }
    async function refresh() {
        const rows: RemotePackage[] = await (await request('')).json()
        remote.replaceChildren(...rows.map(row => new Option(row.id + ' · v' + row.revision, row.id)))
        versions = rows
    }
    function action(label: string, fn: () => Promise<void>) {
        const button = document.createElement('button')
        button.type = 'button'
        button.textContent = label
        button.onclick = async () => {
            if (busy) return
            busy = true
            try { await fn() } catch (error) { status.textContent = String(error) }
            finally { busy = false }
        }
        return button
    }
    token.oninput = () => { versions = undefined; remote.replaceChildren() }
    panel.append(title, token, action('读取版本', async () => {
        await refresh()
        status.textContent = '已读取远端版本'
    }), remote, action('上传所选本地知识包', async () => {
        if (!versions) throw Error('请先读取远端版本')
        const pack = state.packages.find(p => p.id === local.value)
        if (!pack) throw Error('请选择本地知识包')
        const rev = versions.find(row => row.id === pack.id)?.revision || 0
        const {blob} = await u89Encode(pack, state.resources)
        await request('/' + encodeURIComponent(pack.id), {method:'PUT',headers:{'If-Match':'"' + rev + '"'},body:blob})
        await refresh()
        status.textContent = '已上传新版本'
    }), action('下载并预览', async () => {
        if (!remote.value) throw Error('请选择远端知识包')
        const blob = await (await request('/' + encodeURIComponent(remote.value))).blob()
        const dt = new DataTransfer()
        dt.items.add(new File([blob], remote.value + '.kspkg'))
        input.files = dt.files
        input.dispatchEvent(new Event('change'))
    }))
    root.append(panel)
}
Object.assign(window, {attachPackageSync})
