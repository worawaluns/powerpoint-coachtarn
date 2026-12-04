import { Config } from "@remotion/cli/config";

Config.setEntryPoint("src/index.tsx");
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer("angle");
// Sandboxes that cannot download Remotion's browser: point at a preinstalled headless shell with REMOTION_BROWSER.
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
Config.setConcurrency(2);
Config.setDelayRenderTimeoutInMilliseconds(180000);
