interface Adapter { limits: { maxBufferSize: number } }
interface Graphics { requestAdapter(): Promise<Adapter | null> }
type DeviceNavigator = Navigator & {gpu?: Graphics; deviceMemory?: number}

async function inspectCapabilities() {
    const device = navigator as DeviceNavigator
    let adapter: Adapter | null = null
    let gpuError: string | undefined
    try { adapter = await device.gpu?.requestAdapter() ?? null }
    catch (error) { gpuError = String(error) }
    const estimate = await device.storage?.estimate()
    const media = document.createElement('video')
    return {
        logicalProcessors: device.hardwareConcurrency,
        browserReportedMemoryGiB: device.deviceMemory ?? null,
        storageEstimate: estimate ?? null,
        indexedDB: typeof indexedDB !== 'undefined',
        opfsAvailable: typeof device.storage?.getDirectory === 'function',
        webgpuAdapter: !!adapter, maxGpuBufferBytes: adapter?.limits.maxBufferSize ?? null, gpuError,
        h264: media.canPlayType('video/mp4; codecs="avc1.42E01E"'),
        webm: media.canPlayType('video/webm; codecs="vp9"'), workers: typeof Worker !== 'undefined',
        npuInference: '未验证推理后端'
    }
}
Object.assign(window, {inspectCapabilities})
