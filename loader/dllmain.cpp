#include <wil/com.h>
#include "WebView2.h"
#include <WebView2EnvironmentOptions.h>
#include <wrl.h>
using namespace Microsoft::WRL;

#define LOADER_API __declspec(dllexport)

LOADER_API HRESULT CreateEnvironmentWithOptions(
	LPCWSTR browserExecutableFolder,
	LPCWSTR userDataFolder,
	LPCWSTR additionalBrowserArguments,
	LPCWSTR language,
	BOOL browserExtensionsEnabled,

	LPCWSTR customScheme,
	//BOOL customSchemeHasAuthorityComponent,

	ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler * handler
)
{
	auto options = Microsoft::WRL::Make<CoreWebView2EnvironmentOptions>();

	if (additionalBrowserArguments)
		options->put_AdditionalBrowserArguments(additionalBrowserArguments);

	if (language)
		options->put_Language(language);

	options->put_AreBrowserExtensionsEnabled(browserExtensionsEnabled);

	if (customScheme)
	{
		Microsoft::WRL::ComPtr<ICoreWebView2EnvironmentOptions4> options4;
		if (options.As(&options4) == S_OK)
		{
			auto customSchemeRegistration = Microsoft::WRL::Make<CoreWebView2CustomSchemeRegistration>(customScheme);
			customSchemeRegistration->put_TreatAsSecure(TRUE);
			//customSchemeRegistration->put_HasAuthorityComponent(customSchemeHasAuthorityComponent);
			ICoreWebView2CustomSchemeRegistration* registrations[1] = {
				customSchemeRegistration.Get()
			};
			options4->SetCustomSchemeRegistrations(1, static_cast<ICoreWebView2CustomSchemeRegistration**>(registrations));
		}
	}

	return CreateCoreWebView2EnvironmentWithOptions(
		browserExecutableFolder,
		userDataFolder,
		options.Get(),
		handler
	);
	return 0;
}

BOOL APIENTRY DllMain(HMODULE, DWORD, LPVOID)
{
	//switch (ul_reason_for_call)
	//{
	//case DLL_PROCESS_ATTACH:
	//case DLL_THREAD_ATTACH:
	//case DLL_THREAD_DETACH:
	//case DLL_PROCESS_DETACH:
	//	break;
	//}
	return TRUE;
}
