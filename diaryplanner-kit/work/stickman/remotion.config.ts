import { Config } from "@remotion/cli/config";

Config.setEntryPoint("src/index.tsx");
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer("angle");
Config.setConcurrency(2);
Config.setDelayRenderTimeoutInMilliseconds(180000);
