# siteline guide

One page per task. Start with the [README](../README.md) for an overview, install and a quickstart.

## Using siteline

- **[Connecting to a console](connecting.md):** create an API key, pin the console's key, connect through the cloud, and save consoles.
  - Sections: [Creating an API key](connecting.md#creating-an-api-key), [Pinning the console's key](connecting.md#pinning-the-consoles-key), [Trusting a certificate instead](connecting.md#trusting-a-certificate-instead), [Connecting through the cloud](connecting.md#connecting-through-the-cloud), [Saving a console](connecting.md#saving-a-console), [Connecting to a saved console](connecting.md#connecting-to-a-saved-console), [Reading the saved settings](connecting.md#reading-the-saved-settings), [Choosing where they're saved](connecting.md#choosing-where-theyre-saved), [Using the environment](connecting.md#using-the-environment), [Naming a cloud console](connecting.md#naming-a-cloud-console), [Connecting to another URL](connecting.md#connecting-to-another-url), [Setting timeouts and retries](connecting.md#setting-timeouts-and-retries).
- **[Lists and filters](lists.md):** find a site, read pages or every item, count cheaply, and filter.
  - Sections: [Finding a site](lists.md#finding-a-site), [Reading a page](lists.md#reading-a-page), [Reading every item](lists.md#reading-every-item), [Counting without the items](lists.md#counting-without-the-items), [Filtering a list](lists.md#filtering-a-list), [Building a filter](lists.md#building-a-filter).
- **[Models](models.md):** create things, tell kinds apart, change some settings, and read passphrases.
  - Sections: [Reading a model](models.md#reading-a-model), [Creating something](models.md#creating-something), [Telling kinds apart](models.md#telling-kinds-apart), [Changing some settings](models.md#changing-some-settings), [Reading a passphrase](models.md#reading-a-passphrase), [Fields siteline doesn't know](models.md#fields-siteline-doesnt-know).
- **[UniFi Protect](protect.md):** list cameras and devices, change settings, act on devices, take snapshots, and follow events.
  - Sections: [Connecting to Protect](protect.md#connecting-to-protect), [Changing a device's settings](protect.md#changing-a-devices-settings), [Acting on a device](protect.md#acting-on-a-device), [Taking a snapshot](protect.md#taking-a-snapshot), [Following events](protect.md#following-events), [Reading a stream's URL](protect.md#reading-a-streams-url), [Handling Protect's errors](protect.md#handling-protects-errors).
- **[Site Manager](site-manager.md):** read every console, site and device of a UniFi account, and its internet metrics.
  - Sections: [Creating a Site Manager key](site-manager.md#creating-a-site-manager-key), [Checking what a key can reach](site-manager.md#checking-what-a-key-can-reach), [Reading an account](site-manager.md#reading-an-account), [Summing up a site's internet](site-manager.md#summing-up-a-sites-internet), [Reading internet metrics](site-manager.md#reading-internet-metrics), [Querying chosen sites](site-manager.md#querying-chosen-sites), [Hiding a host's private fields](site-manager.md#hiding-a-hosts-private-fields), [Handling errors](site-manager.md#handling-errors).
- **[Hotspot webhooks](webhooks.md):** verify and parse the Hotspot's calls, and answer External Authorization.
  - Sections: [Handling the Hotspot's requests](webhooks.md#handling-the-hotspots-requests).

## Async, testing and errors

- **[Async clients](async.md):** use `AsyncUniFiNetwork`, `AsyncUniFiProtect` and `AsyncUniFiSiteManager` in async code.
  - Sections: [Fetching several things at once](async.md#fetching-several-things-at-once).
- **[Testing](testing.md):** test code that uses siteline, without a console.
  - Sections: [Answering requests in tests](testing.md#answering-requests-in-tests).
- **[Errors](errors.md):** the errors siteline raises, and the console's reasons.
  - Sections: [Knowing what failed](errors.md#knowing-what-failed), [Reading the console's reason](errors.md#reading-the-consoles-reason), [Answers to expect](errors.md#answers-to-expect).

## AI

- **[AI tools and the MCP server](mcp.md):** serve the tools to Claude, choose what they may do, and use them in your own code.
  - Sections: [Serving a console to Claude](mcp.md#serving-a-console-to-claude), [Adding it to Claude Desktop](mcp.md#adding-it-to-claude-desktop), [Updating it](mcp.md#updating-it), [Serving a console from the environment](mcp.md#serving-a-console-from-the-environment), [Choosing what a model may do](mcp.md#choosing-what-a-model-may-do), [Choosing areas](mcp.md#choosing-areas), [Serving it to your network](mcp.md#serving-it-to-your-network), [Serving over HTTP](mcp.md#serving-over-http), [Building a server in your code](mcp.md#building-a-server-in-your-code), [Using the tools in another framework](mcp.md#using-the-tools-in-another-framework).

## Reference

- **[API reference](reference.md):** every public name, and each method's AI tool hint.
- **[Compatibility](compatibility.md):** the releases siteline was modeled on, and what it leaves out.
  - Sections: [What siteline covers](compatibility.md#what-siteline-covers), [What siteline leaves out](compatibility.md#what-siteline-leaves-out), [Using a newer UniFi Network](compatibility.md#using-a-newer-unifi-network).
- **[Changelog](../CHANGELOG.md).**
