import { ImportEntryOpts } from 'import-html-entry-externals';
import { RegistrableApp, StartOpts } from './interfaces';
declare type Lifecycle<T extends object> = (app: RegistrableApp<T>) => Promise<any>;
export declare type LifeCycles<T extends object> = {
    beforeLoad?: Lifecycle<T> | Array<Lifecycle<T>>;
    beforeMount?: Lifecycle<T> | Array<Lifecycle<T>>;
    afterMount?: Lifecycle<T> | Array<Lifecycle<T>>;
    beforeUnmount?: Lifecycle<T> | Array<Lifecycle<T>>;
    afterUnmount?: Lifecycle<T> | Array<Lifecycle<T>>;
};
declare type RegisterMicroAppsOpts = ImportEntryOpts;
export declare function registerMicroApps<T extends object = {}>(apps: Array<RegistrableApp<T>>, lifeCycles?: LifeCycles<T>, opts?: RegisterMicroAppsOpts): void;
export declare function start(opts?: StartOpts): void;
export {};
