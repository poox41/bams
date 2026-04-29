/**
 * @author Kuitos
 * @since 2019-02-26
 */
import { ImportEntryOpts } from 'import-html-entry-externals';
import { RegistrableApp } from './interfaces';
declare type RequestIdleCallbackHandle = any;
declare type RequestIdleCallbackOptions = {
    timeout: number;
};
declare type RequestIdleCallbackDeadline = {
    readonly didTimeout: boolean;
    timeRemaining: () => number;
};
declare global {
    interface Window {
        requestIdleCallback: (callback: (deadline: RequestIdleCallbackDeadline) => void, opts?: RequestIdleCallbackOptions) => RequestIdleCallbackHandle;
        cancelIdleCallback: (handle: RequestIdleCallbackHandle) => void;
    }
    interface Navigator {
        connection: {
            saveData: Function;
            effectiveType: string;
        };
    }
}
export declare function prefetchAfterFirstMounted(apps: RegistrableApp[], opts?: ImportEntryOpts): void;
export declare function prefetchAll(apps: RegistrableApp[], opts?: ImportEntryOpts): void;
export {};
