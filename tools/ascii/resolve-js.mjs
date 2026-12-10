// Node resolve hook: the portfolio imports its modules without an extension
// (as Next.js allows), so retry a missing relative import with ".js".
export async function resolve(specifier, context, next) {
  try {
    return await next(specifier, context);
  } catch (error) {
    if (error.code === 'ERR_MODULE_NOT_FOUND' && specifier.startsWith('.')) {
      return next(`${specifier}.js`, context);
    }
    throw error;
  }
}
